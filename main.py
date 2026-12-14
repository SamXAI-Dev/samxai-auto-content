import asyncio
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote_plus

import edge_tts
import requests
from PIL import Image, ImageDraw, ImageFont

BRAND = "SAMXAI DEVELOPER"
VOICE = os.getenv("TTS_VOICE", "en-US-GuyNeural")
WIDTH, HEIGHT, FPS = 1080, 1920, 25
TARGET_SECONDS = int(os.getenv("VIDEO_TARGET_SECONDS", "45"))
OUT = Path("output")
TMP = Path("tmp")
RSS_FEEDS = [
    "https://news.google.com/rss/search?q=" + quote_plus("Android apps AI tools") + "&hl=en-IN&gl=IN&ceid=IN:en",
    "https://news.google.com/rss/search?q=" + quote_plus("Android features smartphone apps") + "&hl=en-IN&gl=IN&ceid=IN:en",
    "https://www.androidauthority.com/feed/",
    "https://www.xda-developers.com/feed/",
]
HEADERS = {"User-Agent": "SAMXAI-ResearchBot/1.0 (+draft-video-generator)"}


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for item in candidates:
        if Path(item).exists():
            return ImageFont.truetype(item, size)
    return ImageFont.load_default()


def clean_text(value):
    value = html.unescape(re.sub(r"<[^>]+>", " ", value or ""))
    return re.sub(r"\s+", " ", value).strip()


def collect_research():
    seen, items = set(), []
    for url in RSS_FEEDS:
        try:
            response = requests.get(url, headers=HEADERS, timeout=20)
            response.raise_for_status()
            root = ET.fromstring(response.content)
            for node in root.findall(".//item")[:12]:
                title = clean_text(node.findtext("title"))
                summary = clean_text(node.findtext("description"))
                link = clean_text(node.findtext("link"))
                pubdate = clean_text(node.findtext("pubDate"))
                key = title.lower()
                if title and key not in seen:
                    seen.add(key)
                    items.append({
                        "title": title[:220],
                        "summary": summary[:500],
                        "url": link[:500],
                        "published": pubdate[:120],
                    })
        except Exception as exc:
            print(f"RSS skipped ({url}): {exc}")
    if not items:
        raise RuntimeError("No research feed could be reached. Check the RSS sources/network.")
    # Prefer titles mentioning practical consumer technology, but retain source order as tie-breaker.
    keywords = ("android", "app", "google", "ai", "phone", "mobile", "security", "update")
    items.sort(key=lambda x: sum(k in (x["title"] + " " + x["summary"]).lower() for k in keywords), reverse=True)
    return items[:8]


def build_script(item):
    title = item["title"].rstrip(".")
    summary = item["summary"]
    # Keep the narration cautious: RSS is a discovery source, not fact verification.
    summary_line = summary[:180].rstrip(" .") if summary else "The story is being discussed across technology news feeds"
    lines = [
        f"Stop scrolling. Here is one Android and tech update worth checking today.",
        f"Several technology feeds are discussing: {title}.",
        f"Here is the useful takeaway: {summary_line}.",
        "Before changing settings or installing anything, check the original announcement and the app's official release notes.",
        "For Android users, focus on three things: what actually changed, whether it affects your device, and whether the feature is available in your region.",
        "Do not install unknown APK files or share passwords just to try a new feature.",
        "Save this update, verify the details from the official source, and follow SAMXAI DEVELOPER for practical Android and AI tips."
    ]
    return " ".join(lines)


def scene_copy(item):
    title = item["title"]
    return [
        ("TODAY'S TECH RADAR", "Android + AI updates, made simple"),
        ("THE STORY", title[:90]),
        ("WHY IT MATTERS", "Check whether this change affects your phone, apps, or daily workflow."),
        ("VERIFY FIRST", "Read the official announcement and release notes before acting."),
        ("STAY SAFE", "Avoid unknown APKs, suspicious links, and requests for passwords."),
        ("SAVE THIS UPDATE", "Follow SAMXAI DEVELOPER for useful Android + AI tips."),
    ]


def draw_scene(path, index, heading, body):
    im = Image.new("RGB", (WIDTH, HEIGHT), (8, 13, 28))
    d = ImageDraw.Draw(im)
    # layered abstract tech background
    for y in range(HEIGHT):
        t = y / HEIGHT
        c = (int(8 + 9*t), int(13 + 7*t), int(28 + 20*t))
        d.line((0, y, WIDTH, y), fill=c)
    d.ellipse((700, -160, 1320, 460), fill=(18, 49, 82))
    d.ellipse((-280, 1180, 440, 1900), fill=(23, 35, 76))
    d.rounded_rectangle((58, 68, 1022, 1852), radius=48, outline=(47, 87, 135), width=3)
    d.rounded_rectangle((92, 112, 390, 174), radius=25, fill=(22, 80, 126))
    d.text((119, 126), BRAND, font=font(28, True), fill=(235, 245, 255))
    d.text((96, 300), f"0{index+1} / 06", font=font(34, True), fill=(91, 207, 255))
    # accent bar
    d.rounded_rectangle((96, 390, 984, 405), radius=8, fill=(34, 176, 226))
    # wrap text
    def wrap(txt, fnt, max_width):
        words, lines, line = txt.split(), [], ""
        for word in words:
            trial = (line + " " + word).strip()
            if d.textbbox((0, 0), trial, font=fnt)[2] <= max_width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
        return lines
    hf = font(70, True)
    bf = font(48, False)
    y = 560
    for line in wrap(heading.upper(), hf, 850)[:3]:
        d.text((100, y), line, font=hf, fill=(248, 251, 255), stroke_width=1, stroke_fill=(5, 10, 22))
        y += 94
    y += 54
    d.rounded_rectangle((96, y, 984, y + 430), radius=36, fill=(17, 29, 52), outline=(45, 89, 133), width=2)
    y += 66
    for line in wrap(body, bf, 760)[:5]:
        d.text((145, y), line, font=bf, fill=(196, 218, 240))
        y += 72
    d.text((100, 1760), "ANDROID  •  AI  •  PRACTICAL TECH", font=font(25, True), fill=(108, 176, 220))
    im.save(path, quality=92)


async def make_voice(text, audio_path, subtitle_path):
    communicate = edge_tts.Communicate(text, VOICE, rate="+3%", pitch="+0Hz")
    await communicate.save(str(audio_path), str(subtitle_path))


def get_duration(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        check=True, text=True, capture_output=True
    )
    return float(result.stdout.strip())


def escape_filter_path(path):
    return str(path.resolve()).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def make_video(images, audio, subtitles, output):
    duration = get_duration(audio)
    per_scene = duration / len(images)
    segments = []
    for i, image_path in enumerate(images):
        seg = TMP / f"scene_{i:02d}.mp4"
        # Slow Ken Burns movement gives each graphic scene motion without huge assets.
        vf = (
            "scale=1188:2112,"
            "zoompan=z='min(zoom+0.0007,1.08)':"
            "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d=1:s={WIDTH}x{HEIGHT}:fps={FPS},format=yuv420p"
        )
        run([
            "ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(image_path),
            "-t", f"{per_scene:.3f}", "-vf", vf, "-an", "-c:v", "libx264",
            "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", str(seg)
        ])
        segments.append(seg)
    concat_file = TMP / "concat.txt"
    concat_file.write_text("".join(f"file '{p.resolve()}'\n" for p in segments), encoding="utf-8")
    silent = TMP / "silent.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file), "-c", "copy", str(silent)])
    subtitle_filter = f"subtitles='{escape_filter_path(subtitles)}':force_style='FontName=DejaVu Sans,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101420,BorderStyle=3,Outline=2,Shadow=0,Alignment=2,MarginV=115'"
    run([
        "ffmpeg", "-y", "-i", str(silent), "-i", str(audio),
        "-vf", subtitle_filter, "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(output)
    ])


def upload_to_r2(file_path, key):
    required = ["CLOUDFLARE_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_BUCKET_NAME"]
    if not all(os.getenv(k) for k in required):
        print("R2 secrets not configured; skipping R2 upload.")
        return None
    import boto3
    endpoint = f"https://{os.environ['CLOUDFLARE_ACCOUNT_ID']}.r2.cloudflarestorage.com"
    client = boto3.client(
        "s3", endpoint_url=endpoint,
        aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
        aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"],
        region_name="auto"
    )
    client.upload_file(str(file_path), os.environ["R2_BUCKET_NAME"], key, ExtraArgs={"ContentType": "video/mp4"})
    base = os.getenv("R2_PUBLIC_BASE_URL", "").rstrip("/")
    return f"{base}/{key}" if base else f"r2://{os.environ['R2_BUCKET_NAME']}/{key}"


def register_with_worker(metadata):
    base = os.getenv("SAMXAI_WORKER_API_URL", "").rstrip("/")
    token = os.getenv("SAMXAI_WORKER_API_TOKEN", "")
    if not base or not token:
        print("Worker API secrets not configured; skipping D1 registration.")
        return
    response = requests.post(
        base + "/api/videos",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json=metadata, timeout=25
    )
    response.raise_for_status()
    print("Registered draft in Cloudflare D1.")


def main():
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        raise RuntimeError("FFmpeg and ffprobe are required.")
    OUT.mkdir(exist_ok=True)
    TMP.mkdir(exist_ok=True)
    research = collect_research()
    selected = research[0]
    narration = build_script(selected)
    (OUT / "research.json").write_text(json.dumps(research, indent=2, ensure_ascii=False), encoding="utf-8")
    audio, subtitles = TMP / "voice.mp3", TMP / "voice.vtt"
    asyncio.run(make_voice(narration, audio, subtitles))
    actual_duration = get_duration(audio)
    scenes = scene_copy(selected)
    image_paths = []
    for i, (heading, body) in enumerate(scenes):
        image_path = TMP / f"scene_{i:02d}.jpg"
        draw_scene(image_path, i, heading, body)
        image_paths.append(image_path)
    output = OUT / "samxai-short.mp4"
    make_video(image_paths, audio, subtitles, output)
    video_duration = get_duration(output)
    if video_duration < 20 or video_duration > 90:
        raise RuntimeError(f"Video duration outside safety range: {video_duration:.1f}s")
    metadata = {
        "brand": BRAND,
        "title": selected["title"][:100],
        "caption": "A quick Android + tech update. Verify details from the original source before taking action.",
        "hashtags": ["#SAMXAIDEVELOPER", "#AndroidTips", "#AITools", "#TechUpdates"],
        "source_url": selected["url"],
        "voice": VOICE,
        "target_seconds": TARGET_SECONDS,
        "actual_audio_seconds": round(actual_duration, 2),
        "actual_video_seconds": round(video_duration, 2),
        "status": "draft",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "video_file": str(output),
    }
    (OUT / "video_metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    r2_key = f"drafts/{datetime.now(timezone.utc).strftime('%Y/%m/%d')}/samxai-short.mp4"
    public_url = upload_to_r2(output, r2_key)
    if public_url:
        metadata["video_url"] = public_url
        (OUT / "video_metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    register_with_worker(metadata)
    print(f"Created draft: {output} ({video_duration:.1f}s). Review before approval.")


if __name__ == "__main__":
    main()
