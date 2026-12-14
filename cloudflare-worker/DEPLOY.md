# Cloudflare Worker deployment

1. Install Node.js 20+ and npm on a computer (the Worker can also be deployed through Cloudflare's web editor, but Wrangler is the documented route).
2. In this folder run `npm install`.
3. Create a D1 database named `samxai_creator`.
4. Create an R2 bucket named `samxai-video-drafts`.
5. Replace `REPLACE_WITH_D1_DATABASE_ID` in `wrangler.toml` with the real D1 database ID.
6. Run `npx wrangler d1 migrations apply samxai_creator --remote`.
7. Set a long random API token: `npx wrangler secret put API_TOKEN`.
8. Deploy: `npm run deploy`.
9. Test `https://YOUR-WORKER.workers.dev/health`.
10. Add the same API token as GitHub secret `SAMXAI_WORKER_API_TOKEN` and the Worker URL as `SAMXAI_WORKER_API_URL`.

For GitHub-to-R2 uploads, create an R2 S3 API token and add the four R2 secrets listed in README_FIRST.md.

The MCP URL is `https://YOUR-WORKER.workers.dev/mcp`. Add it to Claude as a custom remote connector using API-key authentication with a Bearer Authorization header.

This Worker uses Cloudflare Agents' stateless MCP handler. Confirm package versions against the current Cloudflare docs before deployment if dependency installation reports a version conflict.
