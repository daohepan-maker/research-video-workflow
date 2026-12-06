#!/usr/bin/env python3
import argparse
import json
import os
import subprocess
from pathlib import Path


def run(command, **kwargs):
    return subprocess.run(command, capture_output=True, text=True, **kwargs)


def main():
    parser = argparse.ArgumentParser(description="Validate video, audio and motion, and create contact sheets")
    parser.add_argument("video", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--every", type=float, default=5)
    args = parser.parse_args()
    if not args.video.is_file():
        parser.error(f"Video not found: {args.video}")
    args.out.mkdir(parents=True, exist_ok=True)
    ffprobe = os.getenv("FFPROBE_BIN", "ffprobe")
    ffmpeg = os.getenv("FFMPEG_BIN", "ffmpeg")
    spec = run([ffprobe, "-v", "error", "-show_entries", "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels", "-of", "json", str(args.video)], check=True)
    (args.out / "spec.json").write_text(spec.stdout, encoding="utf-8")
    decode = run([ffmpeg, "-v", "error", "-i", str(args.video), "-f", "null", "NUL" if os.name == "nt" else "/dev/null"])
    (args.out / "decode.txt").write_text(decode.stdout + decode.stderr, encoding="utf-8")
    if decode.returncode:
        raise RuntimeError("Full decode failed")
    loudness = run([ffmpeg, "-hide_banner", "-nostats", "-i", str(args.video), "-filter_complex", "ebur128=peak=true", "-f", "null", "NUL" if os.name == "nt" else "/dev/null"])
    (args.out / "loudness.txt").write_text(loudness.stdout + loudness.stderr, encoding="utf-8")
    run([ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(args.video), "-vf", f"fps=1/{args.every},scale=216:384,tile=5x4", "-frames:v", "1", "-update", "1", str(args.out / "contact.png")], check=True)
    dynamic_pass = None
    dashi = os.getenv("DASHI_HOME")
    checker = Path(dashi) / "pipeline" / "丰富度检查.mjs" if dashi else None
    if checker and checker.exists():
        result = run(["node", str(checker), str(args.video)])
        text = result.stdout + result.stderr
        (args.out / "motion.txt").write_text(text, encoding="utf-8")
        print(text)
        dynamic_pass = "判定：过" in text
    report = {"decode_pass": True, "dynamic_pass": dynamic_pass}
    (args.out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if dynamic_pass is False:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
