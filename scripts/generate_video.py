
import asyncio
import json
import re
import subprocess
from pathlib import Path

import edge_tts

OUTPUT = Path("output")
VOICE = "te-IN-ShrutiNeural"

def run_command(command):
    subprocess.run(command, check=True)

def get_duration(audio_path):
    result = subprocess.check_output([
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(audio_path)
    ])
    return float(result.decode().strip())

def make_subtitles(script, duration, path):
    words = script.split()
    chunks = [
        " ".join(words[i:i + 5])
        for i in range(0, len(words), 5)
    ]

    total_words = sum(len(c.split()) for c in chunks)
    current = 0.0
    lines = []

    for index, chunk in enumerate(chunks, 1):
        start = current
        end = current + duration * len(chunk.split()) / total_words

        def timestamp(seconds):
            ms = int(seconds * 1000)
            h = ms // 3600000
            m = (ms % 3600000) // 60000
            s = (ms % 60000) // 1000
            milli = ms % 1000
            return f"{h:02}:{m:02}:{s:02},{milli:03}"

        lines.extend([
            str(index),
            f"{timestamp(start)} --> {timestamp(end)}",
            chunk,
            ""
        ])
        current = end

    path.write_text("\n".join(lines), encoding="utf-8")

async def create_voice(script, audio_path):
    communicate = edge_tts.Communicate(
        script,
        VOICE,
        rate="+0%",
        volume="+0%"
    )
    await communicate.save(str(audio_path))

def main():
    OUTPUT.mkdir(exist_ok=True)

    json_files = sorted(OUTPUT.glob("*.json"))

    if not json_files:
        raise FileNotFoundError("No generated content JSON found")

    data = json.loads(
        json_files[-1].read_text(encoding="utf-8")
    )

    script = data["script"]
    date = data["date"]

    audio_path = OUTPUT / f"{date}_voice.mp3"
    subtitle_path = OUTPUT / f"{date}_captions.srt"
    video_path = OUTPUT / f"{date}_video.mp4"

    print("Generating Telugu voiceover...")

    asyncio.run(create_voice(script, audio_path))

    duration = get_duration(audio_path)

    print("Creating Telugu subtitles...")

    make_subtitles(script, duration, subtitle_path)

    print("Rendering vertical video...")

    subtitle_filter = (
        "subtitles=output/"
        + subtitle_path.name
        + ":force_style='FontName=Noto Sans Telugu,"
          "FontSize=44,"
          "PrimaryColour=&H00FFFFFF,"
          "OutlineColour=&H00000000,"
          "BorderStyle=1,"
          "Outline=3,"
          "Shadow=1,"
          "Alignment=2,"
          "MarginV=260'"
    )

    run_command([
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", "color=c=0x101827:s=1080x1920:r=30",
        "-i", str(audio_path),
        "-vf",
        "drawbox=x=0:y=0:w=1080:h=18:color=0x8B5CF6:t=fill,"
        + subtitle_filter,
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        "-movflags", "+faststart",
        str(video_path)
    ])

    print("VIDEO GENERATED SUCCESSFULLY")
    print("Title:", data["title"])
    print("Voice:", audio_path)
    print("Subtitles:", subtitle_path)
    print("Video:", video_path)

if __name__ == "__main__":
    main()
