
import os
import re
import subprocess
import requests
import edge_tts
import asyncio
import textwrap
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont

# ---------------- SETTINGS ----------------

BRAND = "SAMXAI DEVELOPER"
OUTPUT = "output"
WIDTH = 720
HEIGHT = 1280
DURATION = 45
VOICE = "en-US-GuyNeural"

os.makedirs(OUTPUT, exist_ok=True)

# ---------------- NEWS ----------------

def get_news():
    url = "https://news.google.com/rss/search?q=Android+AI+technology&hl=en-IN&gl=IN&ceid=IN:en"

    try:
        response = requests.get(url, timeout=20)
        response.raise_for_status()

        root = ET.fromstring(response.content)
        item = root.find(".//item")

        if item is not None:
            title = item.findtext("title", "Latest technology update")
            title = re.sub(r"\s+-\s+[^-]+$", "", title)
            return title.strip()

    except Exception as error:
        print("News error:", error)

    return "The latest Android and AI technology updates"

# ---------------- SCRIPT ----------------

def make_script(topic):
    return [
        f"Stop scrolling! Here's a technology update you should know about.",
        f"Today's topic is {topic}.",
        "Technology is changing fast, and Android and artificial intelligence are leading the way.",
        "This development could be worth watching if you love smartphones, apps, and new technology.",
        "Keep following trusted updates before making decisions based on headlines.",
        "Follow SAMXAI DEVELOPER for more useful technology updates every day."
    ]

# ---------------- VOICE ----------------

async def make_voice(script):
    narration = " ".join(script)

    communicate = edge_tts.Communicate(
        narration,
        VOICE,
        rate="+8%",
        volume="+0%"
    )

    await communicate.save(f"{OUTPUT}/voice.mp3")

# ---------------- IMAGES ----------------

def get_font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]

    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)

    return ImageFont.load_default()

def make_scene(text, number):
    image = Image.new("RGB", (WIDTH, HEIGHT), (8, 13, 35))
    draw = ImageDraw.Draw(image)

    # Decorative background
    draw.ellipse((420, -150, 900, 330), outline=(25, 75, 150), width=5)
    draw.ellipse((-200, 900, 350, 1450), outline=(20, 65, 130), width=5)

    # Branding
    draw.text(
        (45, 55),
        BRAND,
        font=get_font(25, True),
        fill=(70, 190, 255)
    )

    draw.line((45, 105, WIDTH - 45, 105), fill=(45, 100, 180), width=3)

    # Scene number
    draw.text(
        (45, 175),
        f"TECH UPDATE  |  0{number}",
        font=get_font(23, True),
        fill=(255, 190, 70)
    )

    # Main text
    font = get_font(43, True)
    lines = textwrap.wrap(text, width=23)

    y = 390
    for line in lines:
        draw.text((45, y), line, font=font, fill="white")
        y += 65

    # Footer
    draw.text(
        (45, HEIGHT - 105),
        "FOLLOW FOR MORE TECH UPDATES",
        font=get_font(20, True),
        fill=(80, 190, 255)
    )

    image.save(f"{OUTPUT}/scene_{number}.png", optimize=True)

# ---------------- VIDEO ----------------

def make_video():
    script = make_script(get_news())

    with open(f"{OUTPUT}/script.txt", "w", encoding="utf-8") as file:
        file.write("\n".join(script))

    asyncio.run(make_voice(script))

    for i, line in enumerate(script):
        make_scene(line, i + 1)

    # Create a single video from all six scenes.
    inputs = []
    filters = []

    for i in range(6):
        inputs += ["-loop", "1", "-t", "7.5", "-i", f"{OUTPUT}/scene_{i+1}.png"]

        filters.append(
            f"[{i}:v]scale={WIDTH}:{HEIGHT},"
            f"zoompan=z='min(zoom+0.0008,1.06)':"
            f"x='iw/2-(iw/zoom/2)':"
            f"y='ih/2-(ih/zoom/2)':"
            f"d=188:s={WIDTH}x{HEIGHT}:fps=25,"
            f"setsar=1[v{i}]"
        )

    joined = "".join(f"[v{i}]" for i in range(6))
    filters.append(f"{joined}concat=n=6:v=1:a=0[outv]")

    command = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", ";".join(filters),
        "-map", "[outv]",
        "-t", str(DURATION),
        "-an",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "28",
        "-maxrate", "1200k",
        "-bufsize", "2400k",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        f"{OUTPUT}/visuals.mp4"
    ]

    subprocess.run(command, check=True)

    # Combine video and narration, compressing the final result.
    final_command = [
        "ffmpeg", "-y",
        "-i", f"{OUTPUT}/visuals.mp4",
        "-i", f"{OUTPUT}/voice.mp3",
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-t", str(DURATION),
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "28",
        "-maxrate", "1200k",
        "-bufsize", "2400k",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "96k",
        "-movflags", "+faststart",
        f"{OUTPUT}/samxai-short.mp4"
    ]

    subprocess.run(final_command, check=True)

    print("VIDEO CREATED SUCCESSFULLY!")

if __name__ == "__main__":
    make_video()
            
