"""Find edit points for the three Daybreak previews, on the owner's PC.

Run py -3.11 film/cue.py "path to the local recording" with FFmpeg on PATH.
Use one suggested start (seconds) for all three cuts. Audition it first.
The source is read into memory only. No audio or path is written to disk.
"""

import argparse
from pathlib import Path
import subprocess

import numpy as np

from timing import CUTS, FPS, FRAMES


RATE = 12000
STEPS = 4  # quarter-frame analysis
HZ = FPS * STEPS
HOP = RATE // HZ
HIT = 112  # Blender frame 113, the shared braking, crossing or catch pose


def accents(samples):
    """Measure positive spectral changes, with extra weight on low attacks."""
    windows = np.lib.stride_tricks.sliding_window_view(
        np.pad(samples, (256, 256)), 512
    )[::HOP]
    spectrum = np.abs(np.fft.rfft(windows * np.hanning(512), axis=1))
    change = np.maximum(0, np.diff(np.log1p(spectrum), axis=0))

    def relative(series):
        scale = max(float(np.percentile(series, 98)), 1e-6)
        return np.minimum(series / scale, 2)

    bass = relative(change[:, 2:9].mean(axis=1))
    attack = relative(change[:, 9:210].mean(axis=1))
    return 0.6 * bass + 0.4 * attack


def candidates(samples):
    """Rank distinct full excerpts by action, surrounding edit and contrast."""
    length = FRAMES * STEPS
    blocks = len(samples) // HOP
    if blocks < length:
        raise ValueError("Recording is shorter than the preview")
    audio = samples[:blocks * HOP].reshape(blocks, HOP)
    level = np.sqrt(np.mean(audio ** 2, axis=1))
    if not np.isfinite(level).all() or level.max() < 1e-5:
        raise ValueError("No usable sound in this recording")

    onsets = accents(samples)
    start = np.arange(blocks - length + 1)
    hit = start + HIT * STEPS
    # Give secondary cuts one frame of leeway. Keep the hero hit exact.
    near = np.maximum.reduce([np.roll(onsets, i) for i in range(-STEPS, STEPS + 1)])
    cuts = [offset for edit in CUTS.values() for offset in edit]
    support = np.mean([near[start + offset * STEPS] for offset in cuts], axis=0)

    # Prefer a lift out of a quieter phrase and avoid nearly silent tails.
    total = np.r_[0.0, np.cumsum(level, dtype=float)]
    scale = max(float(np.percentile(level, 90)), 1e-6)

    def energy(index, count):
        return (total[index + count] - total[index]) / (count * scale)

    lift = energy(hit, HZ // 2) - energy(hit - HZ // 2, HZ // 2)
    edges = np.minimum(energy(start, HZ), energy(start + length - HZ, HZ))
    score = onsets[hit] + 0.7 * support + 0.45 * lift + 0.35 * edges
    picks = []
    for i in np.argsort(-score, kind="stable"):
        if all(abs(i - previous) >= length for previous in picks):
            picks.append(int(i))
        if len(picks) == 3:
            break
    return [i / HZ for i in picks]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    if not args.source.is_file():
        parser.error("Choose an existing local audio file")
    try:
        pcm = subprocess.check_output(
            [args.ffmpeg, "-nostdin", "-v", "error", "-i", str(args.source.resolve()),
             "-map", "0:a:0", "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"],
            stderr=subprocess.PIPE,
        )
        starts = candidates(np.frombuffer(pcm, dtype="<f4"))
    except (OSError, subprocess.CalledProcessError):
        parser.error("Check FFmpeg and the local recording's audio stream")
    except ValueError as exc:
        parser.error(str(exc))
    for n, start in enumerate(starts, 1):
        print(f"Option {n}   --start {start:.6f}   action at source {start + HIT/FPS:.6f} s")


if __name__ == "__main__":
    main()
