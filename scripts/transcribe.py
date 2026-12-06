#!/usr/bin/env python3
import argparse
import json
import os
import subprocess
from pathlib import Path

from faster_whisper import WhisperModel


def main():
    parser = argparse.ArgumentParser(description="Transcribe narration with word timestamps")
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--model", default="small")
    parser.add_argument("--language", default="zh")
    parser.add_argument("--allow-download", action="store_true", help="Allow model download with user approval")
    args = parser.parse_args()
    if not args.source.is_file():
        parser.error(f"Source not found: {args.source}")
    args.out.mkdir(parents=True, exist_ok=True)
    audio = args.out / "narration.wav"
    subprocess.run([
        os.getenv("FFMPEG_BIN", "ffmpeg"), "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(args.source), "-vn", "-ac", "1", "-ar", "16000", str(audio)
    ], check=True)
    model = WhisperModel(args.model, device="cpu", compute_type="int8", local_files_only=not args.allow_download)
    segments, info = model.transcribe(str(audio), language=args.language, beam_size=5, word_timestamps=True, vad_filter=False)
    result = {"language": info.language, "segments": []}
    for segment in segments:
        item = {
            "start": round(segment.start, 3), "end": round(segment.end, 3), "text": segment.text.strip(),
            "words": [{"start": round(w.start, 3), "end": round(w.end, 3), "text": w.word} for w in segment.words],
        }
        result["segments"].append(item)
        print(f'{item["start"]:7.3f}-{item["end"]:7.3f}  {item["text"]}', flush=True)
    (args.out / "transcript.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    (args.out / "transcript.txt").write_text("\n".join(f'[{s["start"]:06.2f}-{s["end"]:06.2f}] {s["text"]}' for s in result["segments"]), encoding="utf-8")


if __name__ == "__main__":
    main()
