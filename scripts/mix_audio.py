#!/usr/bin/env python3
import argparse
import json
import os
import subprocess
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Mix narration, original BGM and CC0 action cues")
    parser.add_argument("--narration", required=True, type=Path)
    parser.add_argument("--bgm", required=True, type=Path)
    parser.add_argument("--sfx-dir", type=Path)
    parser.add_argument("--cues", type=Path, help="JSON list: file,time,gain,duration,fade_in,fade_out")
    parser.add_argument("--duration", required=True, type=float)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    for path in (args.narration, args.bgm):
        if not path.is_file():
            parser.error(f"Missing audio: {path}")
    cues = json.loads(args.cues.read_text(encoding="utf-8")) if args.cues else []
    inputs = [str(args.narration), str(args.bgm)]
    for cue in cues:
        path = args.sfx_dir / cue["file"] if args.sfx_dir else Path(cue["file"])
        if not path.is_file():
            parser.error(f"Missing SFX: {path}")
        cue["resolved"] = str(path)
        inputs.append(str(path))
    filters = [
        "[0:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=15:release=180,asplit=2[voice][side]",
        "[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.55[music]",
        "[music][side]sidechaincompress=threshold=0.025:ratio=5:attack=20:release=350[ducked]",
    ]
    labels = []
    for index, cue in enumerate(cues, 2):
        duration = float(cue.get("duration", 10))
        gain = float(cue.get("gain", 0.1))
        fade_in = float(cue.get("fade_in", 0.05))
        fade_out = float(cue.get("fade_out", 0.4))
        delay = max(0, int(round(float(cue["time"]) * 1000)))
        filters.append(f"[{index}:a]atrim=0:{duration},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={gain},afade=t=in:st=0:d={fade_in},afade=t=out:st={max(0,duration-fade_out)}:d={fade_out},adelay={delay}|{delay}[s{index}]")
        labels.append(f"[s{index}]")
    filters.append(f"[voice][ducked]{''.join(labels)}amix=inputs={len(labels)+2}:normalize=0:duration=first:dropout_transition=0,alimiter=limit=0.95,loudnorm=I=-16:TP=-1.2:LRA=11,apad[aout]")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    filter_path = args.out.parent / "mix_filter.ffscript"
    filter_path.write_text(";\n".join(filters), encoding="utf-8")
    command = [os.getenv("FFMPEG_BIN", "ffmpeg"), "-y", "-hide_banner", "-loglevel", "error"]
    for path in inputs:
        command += ["-i", path]
    command += ["-filter_complex_script", str(filter_path), "-map", "[aout]", "-t", str(args.duration), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(args.out)]
    subprocess.run(command, check=True)
    print(args.out)


if __name__ == "__main__":
    main()
