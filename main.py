
import os
import re
import requests
import subprocess
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS

RSS_URL = (
    "https://news.google.com/rss/search?"
    "q=Android+apps+OR+AI+tools&hl=en-IN&gl=IN&ceid=IN:en"
)

def get_topic():
    response = requests.get(RSS_URL, timeout=30)
    response.raise_for_status()

    root = ET.fromstring(response.content)
    items = root.findall(".//item")

    if not items:
        raise RuntimeError("No trending topics found.")

    title = items[0].findtext("title", "Useful technology update")
    return title.split(" - ")[0].strip()

def make_script(topic):
    return (
        f"Here is a technology update you should know about. "
        f"Today's topic is {topic}. "
        f"If you are interested in Android apps and artificial "
        f"intelligence, this is worth exploring. "
        f"Follow SAMXAI DEVELOPER for more useful technology updates."
    )

def make_video(topic, script):
    os.makedirs("output", exist_ok=True)

    # Create a vertical background.
    image = Image.new("RGB", (1080, 1920), (15, 22, 45))
    draw = ImageDraw.Draw(image)

    try:
        font_big = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 76
        )
        font_small = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 43
        )
    except OSError:
        font_big = ImageFont.load_default()
        font_small = ImageFont.load_default()

    draw.text((75, 180), "SAMXAI DEVELOPER", font=font_small, fill="#55D6FF")

    words = topic.split()
    lines = []
    line = ""

    for word in words:
        if len(line + " " + word) > 19:
            lines.append(line)
            line = word
        else:
            line = (line + " " + word).strip()

    if line:
        lines.append(line)

    y = 550
    for part in lines[:7]:
        draw.text((75, y), part, font=font_big, fill="white")
        y += 110

    draw.text(
        (75, 1500),
        "FOLLOW FOR MORE TECH UPDATES",
        font=font_small,
        fill="#55D6FF"
    )

    image.save("output/background.png")

    gTTS(script, lang="en").save("output/voice.mp3")

    subprocess.run([
        "ffmpeg", "-y",
        "-loop", "1",
        "-i", "output/background.png",
        "-i", "output/voice.mp3",
        "-c:v", "libx264",
        "-tune", "stillimage",
        "-c:a", "aac",
        "-b:a", "128k",
        "-pix_fmt", "yuv420p",
        "-shortest",
        "-vf", "scale=1080:1920",
        "output/samxai-short.mp4"
    ], check=True)

    with open("output/script.txt", "w", encoding="utf-8") as file:
        file.write(script)

if __name__ == "__main__":
    topic = get_topic()
    script = make_script(topic)
    print("Selected topic:", topic)
    make_video(topic, script)
    print("Video created successfully.")
