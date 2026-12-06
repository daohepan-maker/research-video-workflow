#!/usr/bin/env python3
import argparse
import wave
from pathlib import Path

import numpy as np


def midi(note):
    return 440.0 * 2 ** ((note - 69) / 12)


def main():
    parser = argparse.ArgumentParser(description="Generate an original procedural instrumental score")
    parser.add_argument("--duration", type=float, required=True)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--mood", choices=["tension", "calm"], default="tension")
    args = parser.parse_args()
    if not 0.1 <= args.duration <= 600:
        parser.error("duration must be between 0.1 and 600 seconds")
    sr = 48000
    n = int(round(args.duration * sr))
    t = np.arange(n, dtype=np.float32) / sr
    left = np.zeros(n, dtype=np.float32)
    right = np.zeros(n, dtype=np.float32)
    chords = [(50, 57, 62), (46, 53, 58), (53, 60, 65), (48, 55, 60)]
    chord_len = 8.0
    for start in np.arange(0, args.duration, chord_len):
        i0, i1 = int(start * sr), min(n, int((start + chord_len) * sr))
        if i1 <= i0:
            continue
        local = t[i0:i1] - start
        chord = chords[int(start // chord_len) % len(chords)]
        env = np.minimum(1, local / 1.2) * np.minimum(1, (args.duration - start - local) / 1.2)
        pad = sum(np.sin(2 * np.pi * midi(note) * local) for note in chord) / len(chord)
        gain = (0.055 if args.mood == "tension" else 0.04) * env
        left[i0:i1] += gain * pad
        right[i0:i1] += gain * np.roll(pad, 17)
    pattern = [62, 65, 69, 72, 69, 65, 60, 65]
    step = 0.5 if args.mood == "tension" else 0.75
    for k, start in enumerate(np.arange(5.5, max(5.5, args.duration - 1.5), step)):
        freq = midi(pattern[k % len(pattern)])
        length = min(0.42, args.duration - start)
        count = int(length * sr)
        local = np.arange(count, dtype=np.float32) / sr
        env = (1 - np.exp(-local / 0.015)) * np.exp(-local / 0.16)
        tone = (np.sin(2 * np.pi * freq * local) + 0.25 * np.sin(2 * np.pi * freq * 2 * local)) * env * 0.045
        i0 = int(start * sr)
        pan = 0.25 + 0.5 * ((k % 4) / 3)
        left[i0:i0+count] += tone * (1 - pan)
        right[i0:i0+count] += tone * pan
    opening = min(6.0, args.duration)
    count = int(opening * sr)
    local = np.arange(count, dtype=np.float32) / sr
    riser = np.random.default_rng(26).normal(0, 1, count).astype(np.float32)
    riser *= (local / max(opening, 0.01)) ** 2 * 0.025
    left[:count] += riser
    right[:count] += np.roll(riser, 31)
    for start in np.arange(0, opening, 1.5):
        i0 = int(start * sr)
        count = min(int(0.45 * sr), n - i0)
        local = np.arange(count, dtype=np.float32) / sr
        kick = np.sin(2 * np.pi * (55 * local + 25 * local ** 2)) * np.exp(-local / 0.12) * 0.18
        left[i0:i0+count] += kick
        right[i0:i0+count] += kick
    fade = min(1.5, args.duration / 3)
    if fade > 0:
        end = int(fade * sr)
        left[-end:] *= np.linspace(1, 0, end)
        right[-end:] *= np.linspace(1, 0, end)
    stereo = np.stack([left, right], axis=1)
    peak = float(np.max(np.abs(stereo))) or 1.0
    stereo = np.clip(stereo * (0.35 / peak), -1, 1)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(args.out), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(sr)
        wav.writeframes((stereo * 32767).astype(np.int16).tobytes())
    print(f"{args.out} | {args.duration:.2f}s | 48kHz stereo | original procedural score")


if __name__ == "__main__":
    main()
