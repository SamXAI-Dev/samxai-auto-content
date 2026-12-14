import { createMcpHandler } from "agents/mcp/server";
import { McpServer } from "@modelcontextprotocol/server";
import { z } from "zod";

interface Env {
  DB: D1Database;
  VIDEOS: R2Bucket;
  API_TOKEN: string;
  APP_NAME?: string;
}

const now = () => new Date().toISOString();
const json = (data: unknown, status = 200) =>
  new Response(JSON.stringify(data), {
    status,
    headers: { "content-type": "application/json; charset=utf-8" },
  });

function authorized(request: Request, env: Env) {
  const header = request.headers.get("authorization") || "";
  return Boolean(env.API_TOKEN) && header === `Bearer ${env.API_TOKEN}`;
}

async function listVideos(env: Env, status?: string) {
  if (status) {
    const result = await env.DB.prepare(
      "SELECT * FROM videos WHERE status = ? ORDER BY created_at DESC LIMIT 50"
    ).bind(status).all();
    return result.results;
  }
  const result = await env.DB.prepare(
    "SELECT * FROM videos ORDER BY created_at DESC LIMIT 50"
  ).all();
  return result.results;
}

function buildMcp(env: Env) {
  const server = new McpServer({
    name: "samxai-creator",
    version: "1.0.0",
  });

  server.registerTool(
    "samxai_status",
    {
      title: "SAMXAI system status",
      description: "Check whether the SAMXAI Creator database and video bucket are connected.",
      inputSchema: {},
    },
    async () => {
      const result = await env.DB.prepare("SELECT COUNT(*) AS total FROM videos").first<{ total: number }>();
      return {
        content: [{
          type: "text",
          text: JSON.stringify({
            app: env.APP_NAME || "SAMXAI DEVELOPER Creator",
            database: "connected",
            video_count: result?.total ?? 0,
            publishing: "disabled until official platform authorization is configured",
          }, null, 2),
        }],
      };
    }
  );

  server.registerTool(
    "samxai_list_videos",
    {
      title: "List video drafts",
      description: "List recent SAMXAI videos. Optionally filter by draft, approved, rejected, or scheduled status.",
      inputSchema: { status: z.enum(["draft", "approved", "rejected", "scheduled"]).optional() },
    },
    async ({ status }) => ({
      content: [{ type: "text", text: JSON.stringify(await listVideos(env, status), null, 2) }],
    })
  );

  server.registerTool(
    "samxai_request_generation",
    {
      title: "Request a video draft",
      description: "Create a queued generation request. A GitHub Actions dispatch integration must be configured separately to execute it.",
      inputSchema: {
        topic: z.string().min(3).max(180),
        notes: z.string().max(1000).optional(),
      },
    },
    async ({ topic, notes }) => {
      const id = crypto.randomUUID();
      await env.DB.prepare(
        "INSERT INTO jobs (id, job_type, status, payload, created_at) VALUES (?, 'generate', 'queued', ?, ?)"
      ).bind(id, JSON.stringify({ topic, notes: notes || "" }), now()).run();
      return {
        content: [{
          type: "text",
          text: JSON.stringify({
            accepted: true,
            job_id: id,
            status: "queued",
            note: "The queue record is saved. GitHub Actions dispatch is not wired in this starter release.",
          }, null, 2),
        }],
      };
    }
  );

  server.registerTool(
    "samxai_approve_and_schedule",
    {
      title: "Approve and schedule a video",
      description: "Record the user's approval and desired publish time. This does not publish to social platforms yet.",
      inputSchema: {
        video_id: z.string().min(1),
        scheduled_at: z.string().datetime(),
      },
    },
    async ({ video_id, scheduled_at }) => {
      const found = await env.DB.prepare("SELECT id FROM videos WHERE id = ?").bind(video_id).first();
      if (!found) {
        return { isError: true, content: [{ type: "text", text: "Video ID not found." }] };
      }
      await env.DB.prepare(
        "UPDATE videos SET status = 'scheduled', scheduled_at = ?, updated_at = ? WHERE id = ?"
      ).bind(scheduled_at, now(), video_id).run();
      return {
        content: [{
          type: "text",
          text: JSON.stringify({
            approved: true,
            scheduled_at,
            publishing: "not active — Instagram/YouTube API integration is not included yet",
          }, null, 2),
        }],
      };
    }
  );

  server.registerTool(
    "samxai_reject_video",
    {
      title: "Reject a video draft",
      description: "Mark a draft as rejected so it is not treated as approved.",
      inputSchema: { video_id: z.string().min(1) },
    },
    async ({ video_id }) => {
      const result = await env.DB.prepare(
        "UPDATE videos SET status = 'rejected', updated_at = ? WHERE id = ? AND status IN ('draft','approved','scheduled')"
      ).bind(now(), video_id).run();
      return {
        content: [{
          type: "text",
          text: result.meta.changes
            ? `Video ${video_id} marked rejected.`
            : "No matching active draft was found.",
        }],
      };
    }
  );

  return server;
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);

    if (url.pathname === "/health") {
      return json({ ok: true, service: "samxai-creator-mcp", time: now() });
    }

    // The MCP endpoint uses an API key accepted by Claude custom connectors.
    if (url.pathname === "/mcp") {
      if (!authorized(request, env)) return json({ error: "Unauthorized" }, 401);
      return createMcpHandler(() => buildMcp(env))(request);
    }

    if (url.pathname === "/api/videos" && request.method === "POST") {
      if (!authorized(request, env)) return json({ error: "Unauthorized" }, 401);
      let body: any;
      try { body = await request.json(); } catch { return json({ error: "Invalid JSON" }, 400); }
      if (!body || typeof body.title !== "string" || !body.title.trim()) {
        return json({ error: "title is required" }, 400);
      }
      const id = crypto.randomUUID();
      await env.DB.prepare(
        `INSERT INTO videos
         (id, title, caption, hashtags, source_url, video_url, status, created_at, updated_at)
         VALUES (?, ?, ?, ?, ?, ?, 'draft', ?, ?)`
      ).bind(
        id, body.title.slice(0, 200), String(body.caption || "").slice(0, 2000),
        JSON.stringify(body.hashtags || []), String(body.source_url || ""),
        String(body.video_url || ""), now(), now()
      ).run();
      return json({ ok: true, id, status: "draft" }, 201);
    }

    if (url.pathname === "/api/videos" && request.method === "GET") {
      if (!authorized(request, env)) return json({ error: "Unauthorized" }, 401);
      return json(await listVideos(env, url.searchParams.get("status") || undefined));
    }

    if (url.pathname === "/api/approve" && request.method === "POST") {
      if (!authorized(request, env)) return json({ error: "Unauthorized" }, 401);
      let body: any;
      try { body = await request.json(); } catch { return json({ error: "Invalid JSON" }, 400); }
      if (!body.video_id || !body.scheduled_at) return json({ error: "video_id and scheduled_at required" }, 400);
      const result = await env.DB.prepare(
        "UPDATE videos SET status='scheduled', scheduled_at=?, updated_at=? WHERE id=?"
      ).bind(String(body.scheduled_at), now(), String(body.video_id)).run();
      return json({ ok: result.meta.changes > 0, publishing: "disabled" });
    }

    return json({ error: "Not found" }, 404);
  },
};
