# SAMXAI DEVELOPER — Full Replacement Package

This ZIP is a **new package for manual upload**. It has not been pushed to your GitHub repository.
The previous GitHub update attempts failed before writing, so your existing repository is still unchanged.

## What this package contains

### Replace these existing GitHub files
- `main.py`
- `requirements.txt`
- `.github/workflows/daily.yml`
- `README.md`

### Add these new files
- `.gitignore`
- `cloudflare-worker/` — remote MCP connector + D1 migration
- `infinityfree-dashboard/` — optional lightweight PHP status page

Do not delete unrelated files in your repository. When uploading, replace only the four files listed above and add the new folders/files.

## What works in this package

- Daily scheduled draft generation through GitHub Actions (10:00 AM India time).
- Topic discovery from several public RSS feeds, not just the first feed item.
- Male English narration using Microsoft Edge TTS (`en-US-GuyNeural`).
- 9:16 1080×1920 multi-scene motion-graphic video with subtle camera movement.
- Burned-in speech captions from the generated narration subtitle file.
- MP4 output validation and GitHub artifact for review.
- Remote MCP connector tools for checking status, listing drafts, requesting generation, approving/scheduling a draft, and rejecting a draft.
- D1 metadata storage and optional R2 video storage.

## Important limitations — read before setup

1. **This is not yet an automatic Instagram/YouTube publisher.** Approval and scheduling are recorded, but the final Meta/YouTube publishing integration is intentionally disabled until official account authorization and platform API setup are completed.
2. The worker is an MCP control plane; it does not render videos. GitHub Actions renders the video.
3. R2 upload and D1 registration require Cloudflare setup and GitHub secrets. Without those secrets, the MP4 is still saved as a 7-day GitHub Actions artifact.
4. Edge TTS needs internet access during the GitHub Actions run. It is a free service, but availability/terms can change.
5. RSS headlines are idea sources, not independently verified facts. The generated narration uses cautious wording and should be reviewed before approval.
6. Free-tier quotas, account eligibility, and API terms can change. ₹0/month cannot be guaranteed.

## Safe replacement order

1. Download and extract this ZIP.
2. In GitHub, open `SamXAI-Dev/samxai-auto-content`.
3. Replace the four existing files listed above with the matching files from this ZIP.
4. Add the new `.gitignore`, `cloudflare-worker/`, and `infinityfree-dashboard/` files.
5. Commit the changes.
6. Open **Actions → SAMXAI Daily Draft** and run it manually once.
7. Check the generated MP4 artifact before enabling any approval workflow.

Do not paste passwords, API keys, Cloudflare tokens, or social-media tokens into source files. Use GitHub Actions secrets and Cloudflare Worker secrets.

## Required GitHub secrets (optional integrations)

For R2 upload:
- `CLOUDFLARE_ACCOUNT_ID`
- `R2_ACCESS_KEY_ID`
- `R2_SECRET_ACCESS_KEY`
- `R2_BUCKET_NAME`
- `R2_PUBLIC_BASE_URL` (optional; only if you configure a public/custom domain for the bucket)

For D1 registration:
- `SAMXAI_WORKER_API_URL` — worker base URL, without a trailing slash
- `SAMXAI_WORKER_API_TOKEN` — same secret configured in the Worker

The workflow still creates an artifact if optional Cloudflare secrets are absent.

## Claude custom connector

After deploying the Worker and configuring its secret, use:
`https://YOUR-WORKER-NAME.YOUR-SUBDOMAIN.workers.dev/mcp`

In Claude, go to **Settings/Customize → Connectors → Add custom connector** and enter that URL. Select API key authentication and send the key as `Authorization: Bearer ...` if Claude detects API-key auth.

Claude's Free plan currently allows one custom remote connector according to its help article. Connector availability and UI labels can change.
