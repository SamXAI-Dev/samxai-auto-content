import os
import re
import asyncio
import subprocess
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont
import edge_tts

WIDTH, HEIGHT = 1080, 1920
FPS = 30
SCENE_SECONDS = 7.5
VOICE = "en-US-GuyNeural"

RSS_URL = (
    "https://news.google.com/rss/search?"
    "q=Android+apps+OR+AI+tools&hl=en-IN&gl=IN&ceid=IN:en"
)

def get_font(size, bold=False):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]
    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def get_topic():
    response = requests_get(RSS_URL)
    root = ET.fromstring(response)
    items = root.findall(".//item")
    if not items:
        raise RuntimeError("No technology topics found.")

    title = items[0].findtext("title", "Useful AI technology")
    title = title.split(" - ")[0].strip()
    return title[:100]

def requests_get(url):
    import requests
    response = requests.get(
        url,
        timeout=30,
        headers={"User-Agent": "Mozilla/5.0"}
    )
    response.raise_for_status()
    return response.text

def make_script(topic):
    clean = topic.rstrip(" .!?")
    return [
        ("STOP SCROLLING", 
         f"Here is a technology update you should not miss. "
         f"Today's topic is {clean}."),
        ("WHAT'S HAPPENING?",
         f"This topic is getting attention in the world of Android "
         f"and artificial intelligence. But what does it actually mean?"),
        ("WHY IT MATTERS",
         "The important thing is how technology can save time, "
         "make everyday tasks easier, and open up new possibilities."),
        ("WHAT TO CHECK",
         "Before trying any new app or tool, check its features, "
         "recent reviews, privacy policy, and whether it is trustworthy."),
        ("OUR TAKE",
         "Do not follow every trend blindly. Explore the technology, "
         "test it carefully, and decide whether it is genuinely useful."),
        ("FOLLOW FOR MORE",
         "Want more useful Android apps, AI tools, and tech updates? "
         "Follow SAMXAI DEVELOPER. Share this with a friend!")
    ]

def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines, line = [], ""

    for word in words:
        test = (line + " " + word).strip()
        if draw.textbbox((0, 0), test, font=font)[2] <= max_width:
            line = test
        else:
            if line:
                lines.append(line)
            line = word

    if line:
        lines.append(line)

    return lines

def make_scene(index, heading, caption, topic):
    image = Image.new("RGB", (WIDTH, HEIGHT), (7, 13, 31))
    draw = ImageDraw.Draw(image)

    # Decorative neon-style circles and lines
    for i in range(5):
        x = 780 + i * 35
        draw.ellipse(
            (x - 180, 180 + i * 90, x + 180, 540 + i * 90),
            outline=(15, 90 + i * 15, 160 + i * 12),
            width=5
        )

    draw.rounded_rectangle(
        (55, 65, 1025, 180),
        radius=38,
        fill=(15, 31, 61),
        outline=(30, 160, 220),
        width=3
    )

    brand_font = get_font(43, True)
    draw.text(
        (95, 95),
        "SAMXAI DEVELOPER",
        font=brand_font,
        fill=(75, 220, 255)
    )

    small_font = get_font(34, True)
    draw.text(
        (75, 300),
        f"TECH UPDATE  /  0{index + 1}",
        font=small_font,
        fill=(255, 185, 75)
    )

    heading_font = get_font(88, True)
    y = 520
    for line in wrap_text(draw, heading, heading_font, 900):
        draw.text((75, y), line, font=heading_font, fill="white")
        y += 110

    # Topic panel
    draw.rounded_rectangle(
        (65, 900, 1015, 1450),
        radius=45,
        fill=(15, 29, 57),
        outline=(36, 113, 174),
        width=4
    )

    body_font = get_font(49)
    y = 1010
    for line in wrap_text(draw, caption, body_font, 830):
        draw.text((115, y), line, font=body_font, fill=(225, 235, 250))
        y += 75

    footer_font = get_font(35, True)
    draw.text(
        (75, 1690),
        "ANDROID  •  AI  •  TECHNOLOGY",
        font=footer_font,
        fill=(75, 220, 255)
    )

    draw.text(
        (75, 1780),
        "FOLLOW FOR MORE TECH",
        font=get_font(38, True),
        fill=(255, 185, 75)
    )

    image.save(f"output/scene_{index}.png")

async def create_voice(script):
    narration = " ".join(caption for _, caption in script)
    communicate = edge_tts.Communicate(
        narration,
        VOICE,
        rate="-5%",
        pitch="-2Hz"
    )
    await communicate.save("output/voice.mp3")
    with open("output/script.txt", "w", encoding="utf-8") as f:
        f.write(narration)

def create_video(script, topic):
    os.makedirs("output", exist_ok=True)
    concat_file = "output/clips.txt"

    for i, (heading, caption) in enumerate(script):
        make_scene(i, heading, caption, topic)

        clip = f"output/clip_{i}.mp4"
        frames = int(SCENE_SECONDS * FPS)

        subprocess.run([
            "ffmpeg", "-y",
            "-loop", "1",
            "-i", f"output/scene_{i}.png",
            "-vf",
            f"zoompan=z='min(zoom+0.0005,1.08)':"
            f"d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS},"
            "format=yuv420p",
            "-t", str(SCENE_SECONDS),
            "-an",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-pix_fmt", "yuv420p",
            clip
        ], check=True)

    with open(concat_file, "w", encoding="utf-8") as f:
        for i in range(len(script)):
            f.write(f"file 'clip_{i}.mp4'\n")

    subprocess.run([
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", "output/clips.txt",
        "-c", "copy",
        "output/visuals.mp4"
    ], check=True)

    subprocess.run([
        "ffmpeg", "-y",
        "-i", "output/visuals.mp4",
        "-i", "output/voice.mp3",
        "-filter_complex",
        "[1:a]apad=pad_dur=45[a]",
        "-map", "0:v",
        "-map", "[a]",
        "-t", "45",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        "output/samxai-short.mp4"
    ], check=True)

async def main():
    os.makedirs("output", exist_ok=True)
    topic = get_topic()
    print("Selected topic:", topic)

    script = make_script(topic)
    await create_voice(script)
    create_video(script, topic)

    print("Professional 45-second video created.")

if __name__ == "__main__":
    asyncio.run(main())
            
