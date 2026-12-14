# SAMXAI setup checklist

## GitHub repository
- [ ] Replace `main.py`
- [ ] Replace `requirements.txt`
- [ ] Replace `.github/workflows/daily.yml`
- [ ] Replace `README.md`
- [ ] Add `.gitignore`
- [ ] Add `cloudflare-worker/` folder
- [ ] Add `infinityfree-dashboard/` folder
- [ ] Commit once all files are uploaded
- [ ] Run Actions manually
- [ ] Download and watch the MP4 artifact

## Cloudflare (optional, for persistent metadata/video)
- [ ] Create D1 database
- [ ] Create R2 bucket
- [ ] Set Worker API_TOKEN secret
- [ ] Deploy Worker
- [ ] Add GitHub secrets for Worker and R2
- [ ] Confirm a generated draft appears in D1

## Claude
- [ ] Add custom connector URL ending in `/mcp`
- [ ] Choose API key / Bearer authentication
- [ ] Connect and test `samxai_status`
- [ ] Test `samxai_list_videos`

## Not enabled yet
- [ ] GitHub workflow dispatch from MCP generation requests
- [ ] Instagram Graph API authorization and publishing
- [ ] YouTube Data API authorization and publishing
- [ ] Real scheduled publisher with retry/monitoring
