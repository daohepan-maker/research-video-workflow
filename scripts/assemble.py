#!/usr/bin/env python3
import argparse
import os
import subprocess
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Concatenate rendered parts and attach a final mix")
    parser.add_argument("--parts", nargs="+", required=True, type=Path)
    parser.add_argument("--mix", type=Path)
    parser.add_argument("--duration", type=float)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    for part in args.parts:
        if not part.is_file():
            parser.error(f"Missing part: {part}")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    listing = args.out.parent / "concat.txt"
    listing.write_text("\n".join(f"file '{part.resolve()}'" for part in args.parts), encoding="utf-8")
    command = [os.getenv("FFMPEG_BIN", "ffmpeg"), "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(listing)]
    if args.mix:
        command += ["-i", str(args.mix)]
    if args.mix:
        command += ["-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    else:
        command += ["-an", "-c:v", "copy"]
    if args.duration:
        command += ["-t", str(args.duration)]
    command += ["-movflags", "+faststart", str(args.out)]
    subprocess.run(command, check=True)
    subprocess.run([os.getenv("FFPROBE_BIN", "ffprobe"), "-v", "error", "-show_entries", "format=duration,size", "-of", "json", str(args.out)], check=True)


if __name__ == "__main__":
    main()
