
import asyncio
import json
import math
import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import edge_tts

OUTPUT = Path("output")
W, H, FPS = 1080, 1920, 30
VOICE = "te-IN-ShrutiNeural"

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

PALETTES = [
    ((10, 18, 45), (67, 35, 120)),
    ((8, 35, 55), (15, 105, 120)),
    ((35, 18, 65), (115, 35, 95)),
    ((12, 35, 45), (45, 95, 80)),
    ((25, 20, 55), (75, 55, 145)),
]

def run(cmd):
    subprocess.run(cmd, check=True)

def get_duration(path):
    result = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path)
    ])
    return float(result.decode().strip())

def split_scenes(script):
    sentences = [
        s.strip() for s in re.split(r"(?<=[.!?।])\s+", script)
        if s.strip()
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

    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img, "RGBA")

    for y in range(H):
        t = y / H
        color = tuple(
            int(top[c] * (1-t) + bottom[c] * t)
            for c in range(3)
        )
        draw.line((0, y, W, y), fill=color)

    draw.ellipse(
        (650, 200, 1250, 800),
        fill=(255, 255, 255, 18)
    )

    draw.ellipse(
        (-250, 1150, 450, 1850),
        fill=(180, 130, 255, 24)
    )

    font = ImageFont.truetype(FONT, 34)

    draw.rounded_rectangle(
        (70, 75, 1010, 92),
        radius=8,
        fill=(180, 140, 255, 230)
    )

    draw.text(
        (75, 125),
        "TELUGU SHORTS",
        font=font,
        fill="white"
    )

    draw.text(
        (75, 1740),
        f"SCENE {index+1}/{total}",
        font=font,
        fill=(225, 225, 245)
    )

    img.save(path)

async def generate_voice(script, path):
    communicate = edge_tts.Communicate(
        script,
        VOICE,
        rate="-5%",
        volume="+0%"
    )
    await communicate.save(str(path))

def make_subtitles(script, duration, path):
    words = script.split()
    chunks = [
        " ".join(words[i:i+5])
        for i in range(0, len(words), 5)
    ]

    total = max(1, len(words))
    current = 0.0
    lines = []

    def stamp(seconds):
        ms = int(seconds * 1000)
        h = ms // 3600000
        m = (ms % 3600000) // 60000
        s = (ms % 60000) // 1000
        milli = ms % 1000
        return f"{h:02}:{m:02}:{s:02},{milli:03}"

    for i, chunk in enumerate(chunks, 1):
        start = current
        end = start + duration * len(chunk.split()) / total

        lines.extend([
            str(i),
            f"{stamp(start)} --> {stamp(end)}",
            chunk,
            ""
        ])
        current = end

    path.write_text("\n".join(lines), encoding="utf-8")

def main():
    OUTPUT.mkdir(exist_ok=True)

    files = sorted(OUTPUT.glob("*.json"))
    if not files:
        raise FileNotFoundError("Content JSON not found")

    data = json.loads(
        files[-1].read_text(encoding="utf-8")
    )

    script = data["script"].strip()
    date = data["date"]

    if not script:
        raise ValueError("Empty script")

    audio = OUTPUT / f"{date}_voice.mp3"
    subtitle = OUTPUT / f"{date}_captions.srt"
    video = OUTPUT / f"{date}_video.mp4"

    print("1. Generating Telugu voice")

    asyncio.run(generate_voice(script, audio))
    duration = get_duration(audio)

    print("Audio duration:", duration)

    print("2. Creating subtitles")

    make_subtitles(script, duration, subtitle)

    print("3. Creating scenes")

    scenes = split_scenes(script)
    scene_duration = duration / len(scenes)

    scene_paths = []

    for i in range(len(scenes)):
        path = OUTPUT / f"scene_{i+1:02}.png"
        create_background(i, len(scenes), path)
        scene_paths.append(path)

    print("4. Rendering video")

    command = ["ffmpeg", "-y"]
    for path in scene_paths:
        command += [
            "-loop", "1",
            "-framerate", str(FPS),
            "-t", f"{scene_duration:.6f}",
            "-i", str(path)
        ]

    audio_index = len(scene_paths)
    command += ["-i", str(audio)]

    filters = []

    for i in range(len(scene_paths)):
        filters.append(
            f"[{i}:v]"
            f"scale={W}:{H},setsar=1,"
            f"trim=duration={scene_duration:.6f},"
            f"setpts=PTS-STARTPTS,fps={FPS}"
            f"[v{i}]"
        )

    inputs = "".join(
        f"[v{i}]" for i in range(len(scene_paths))
    )

    subtitle_filter = (
        f"subtitles=filename=output/{subtitle.name}:"
        "fontsdir=/usr/share/fonts/truetype/noto:"
        "force_style='FontName=Noto Sans Telugu,"
        "FontSize=42,Alignment=2,MarginV=280,"
        "Outline=3,Shadow=1,BorderStyle=1,"
        "PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00000000'"
    )

    filters.append(
        inputs
        + f"concat=n={len(scene_paths)}:v=1:a=0,"
        + f"fps={FPS},{subtitle_filter}[vout]"
    )

    command += [
        "-filter_complex", ";".join(filters),
        "-map", "[vout]",
        "-map", f"{audio_index}:a:0",
        "-t", f"{duration:.6f}",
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
    ]

    run(command)

    final_duration = get_duration(video)

    if abs(final_duration - duration) > 0.5:
        raise RuntimeError(
            f"Duration mismatch: audio={duration}, video={final_duration}"
        )

    print("VIDEO GENERATED SUCCESSFULLY")
    print("Duration:", final_duration)
    print("Video:", video)

if __name__ == "__main__":
    main()
