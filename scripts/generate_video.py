
import asyncio
import json
import math
import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import edge_tts

OUTPUT = Path("output")
WIDTH = 1080
HEIGHT = 1920
FPS = 30
VOICE = "te-IN-ShrutiNeural"

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

PALETTES = [
    ((10, 18, 45), (67, 35, 120)),
    ((8, 35, 55), (15, 105, 120)),
    ((35, 18, 65), (115, 35, 95)),
    ((12, 35, 45), (45, 95, 80)),
    ((25, 20, 55), (75, 55, 145)),
]

def run(cmd):
    subprocess.run(cmd, check=True)

def probe_duration(path):
    result = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path)
    ])
    return float(result.decode().strip())

def timestamp(seconds):
    ms = max(0, int(seconds * 1000))
    h = ms // 3600000
    m = (ms % 3600000) // 60000
    s = (ms % 60000) // 1000
    milli = ms % 1000
    return f"{h:02}:{m:02}:{s:02},{milli:03}"

def split_text(text, words_per_line=5):
    words = text.split()
    return [
        " ".join(words[i:i + words_per_line])
        for i in range(0, len(words), words_per_line)
    ]

def create_subtitles(script, duration, path):
    chunks = split_text(script, 5)

    if not chunks:
        raise ValueError("Empty Telugu script")

    total_words = max(1, len(script.split()))
    current = 0.0
    content = []

    for i, chunk in enumerate(chunks, 1):
        start = current
        end = start + duration * len(chunk.split()) / total_words

        content.extend([
            str(i),
            f"{timestamp(start)} --> {timestamp(end)}",
            chunk,
            ""
        ])
        current = end

    path.write_text("\n".join(content), encoding="utf-8")

def split_scenes(script):
    sentences = [
        x.strip() for x in
        re.split(r"(?<=[.!?।])\s+", script)
        if x.strip()
    ]

    if len(sentences) < 3:
        words = script.split()
        size = max(1, math.ceil(len(words) / 4))
        sentences = [
            " ".join(words[i:i + size])
            for i in range(0, len(words), size)
        ]

    return sentences[:5]

def create_background(index, total, path):
    top, bottom = PALETTES[index % len(PALETTES)]

    image = Image.new("RGB", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(image, "RGBA")

    # Smooth vertical gradient
    for y in range(HEIGHT):
        t = y / HEIGHT
        color = tuple(
            int(top[c] * (1 - t) + bottom[c] * t)
            for c in range(3)
        )
        draw.line((0, y, WIDTH, y), fill=color)

    # Decorative cinematic circles
    draw.ellipse(
        (650, 230, 1250, 830),
        fill=(255, 255, 255, 12)
    )
    draw.ellipse(
        (-260, 1100, 430, 1790),
        fill=(180, 130, 255, 22)
    )

    # Top accent
    draw.rounded_rectangle(
        (70, 75, 1010, 92),
        radius=9,
        fill=(180, 140, 255, 230)
    )

    font = ImageFont.truetype(FONT_PATH, 34)

    draw.text(
        (75, 125),
        "TELUGU SHORTS  |  DAILY",
        font=font,
        fill=(230, 225, 255)
    )

    small_font = ImageFont.truetype(FONT_PATH, 28)

    draw.text(
        (75, 1740),
        f"SCENE {index + 1} / {total}",
        font=small_font,
        fill=(220, 220, 245)
    )

    image.save(path)

async def generate_voice(script, audio_path):
    voice = edge_tts.Communicate(
        script,
        VOICE,
        rate="-5%",
        volume="+0%"
    )
    await voice.save(str(audio_path))

def create_scene_list(scenes, duration, list_path):
    scene_duration = duration / len(scenes)
    lines = []

    for i in range(len(scenes)):
        lines.append(f"file 'scene_{i + 1:02}.png'")
        lines.append(f"duration {scene_duration:.4f}")

    # Repeat final frame for concat demuxer
    lines.append(f"file 'scene_{len(scenes):02}.png'")

    list_path.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8"
    )

def main():
    OUTPUT.mkdir(exist_ok=True)

    json_files = sorted(OUTPUT.glob("*.json"))

    if not json_files:
        raise FileNotFoundError(
            "No content JSON found in output folder"
        )

    data = json.loads(
        json_files[-1].read_text(encoding="utf-8")
    )

    script = data.get("script", "").strip()
    date = data.get("date", "daily")

    if not script:
        raise ValueError("Script is empty")

    audio = OUTPUT / f"{date}_voice.mp3"
    subtitles = OUTPUT / f"{date}_captions.srt"
    video = OUTPUT / f"{date}_video.mp4"
    scene_list = OUTPUT / "scenes.txt"

    print("1. Generating Telugu voice...")

    asyncio.run(generate_voice(script, audio))

    duration = probe_duration(audio)

    print("Audio duration:", round(duration, 2), "seconds")

    print("2. Creating subtitles...")

    create_subtitles(script, duration, subtitles)

    print("3. Creating visual scenes...")

    scene_texts = split_scenes(script)

    for i in range(len(scene_texts)):
        scene_path = OUTPUT / f"scene_{i + 1:02}.png"
        create_background(i, len(scene_texts), scene_path)

    create_scene_list(
        scene_texts,
        duration,
        scene_list
    )

    print("4. Rendering vertical video...")

    subtitle_filter = (
        f"subtitles=filename=output/{subtitles.name}:"
        "fontsdir=/usr/share/fonts/truetype/noto:"
        "force_style='FontName=Noto Sans Telugu,"
        "FontSize=42,"
        "Alignment=2,"
        "MarginV=280,"
        "Outline=3,"
        "Shadow=1,"
        "BorderStyle=1,"
        "PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00000000'"
    )

    run([
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(scene_list),
        "-i", str(audio),
        "-t", str(duration),
        "-vf",
        f"zoompan=z='min(zoom+0.00015,1.06)':d=1:s={WIDTH}x{HEIGHT}:fps={FPS},setsar=1,{subtitle_filter}",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "23",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "128k",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-shortest",
        "-movflags", "+faststart",
        str(video)
    ])

    print("--------------------------------")
    print("VIDEO GENERATED SUCCESSFULLY")
    print("Title:", data.get("title", "Telugu Short"))
    print("Scenes:", len(scene_texts))
    print("Duration:", round(duration, 2))
    print("Video:", video)
    print("Voice:", audio)
    print("Subtitles:", subtitles)
    print("--------------------------------")

if __name__ == "__main__":
    main()
