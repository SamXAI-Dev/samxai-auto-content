# SAMXAI DEVELOPER — Daily Draft Generator

A cloud-based draft video generator for SAMXAI DEVELOPER. GitHub Actions runs on a daily schedule and creates a reviewable vertical short. It does not publish to Instagram or YouTube.

## Output
- `output/samxai-short.mp4`
- `output/video_metadata.json`
- `output/research.json`

## Run locally
Python 3.11+, FFmpeg, and internet access are required.

```bash
pip install -r requirements.txt
python main.py
```

## GitHub Actions
The scheduled workflow runs at 04:30 UTC (10:00 AM IST). You can also run it manually from the Actions tab.

## Design and safety
The generator uses public RSS feeds for topic discovery. Headlines are not treated as proof. Check the claims and preview the complete video before approval.
