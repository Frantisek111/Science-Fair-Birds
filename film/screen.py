"""Screen the chosen pairs of Daybreak prototypes locally on Windows."""

import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from cue import RATE
from timing import CUTS, FPS, FRAMES, ORIGINALS, events


SECONDS = FRAMES / FPS
LOOK = Path.home() / ".codex/skills/motionmaxxing/scripts/look.py"


def audio(path, start=0):
    """Decode just this excerpt into memory, independently of the export."""
    data = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-i", str(path),
        "-ss", str(start), "-t", str(SECONDS), "-map", "0:a:0",
        "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-",
    ])
    samples = np.frombuffer(data, dtype="<f4")
    if len(samples) < RATE * (SECONDS - 1 / FPS):
        raise ValueError("Incomplete audio")
    if not np.isfinite(samples).all() or np.std(samples) < 1e-5:
        raise ValueError("No usable sound")
    return samples - samples.mean()


def alignment(reference, actual):
    """Find a possible audio slip within six frames despite AAC and edge fades."""
    count = min(len(reference), len(actual))
    a, b = reference[:count], actual[:count]
    # Zero padding keeps the start and end of the phrase from wrapping together.
    spectrum = np.fft.rfft(b, 2 * count) * np.fft.rfft(a, 2 * count).conj()
    corr = np.fft.irfft(spectrum, 2 * count) / (np.linalg.norm(a) * np.linalg.norm(b))
    window = 6 * RATE // FPS
    offsets = np.arange(-window, window + 1)
    delay = int(offsets[np.argmax(corr[offsets])])
    return delay / RATE, float(corr[delay])


def inspect_movie(movie, portrait, reference):
    streams = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", str(movie)
    ]))["streams"]
    video, = (s for s in streams if s["codec_type"] == "video")
    sound, = (s for s in streams if s["codec_type"] == "audio")
    dimensions = (video["width"], video["height"])
    if dimensions != ((720, 1280) if portrait else (1280, 720)):
        raise ValueError(f"Unexpected preview dimensions {dimensions}")
    if (video["codec_name"], video["pix_fmt"], sound["codec_name"]) != (
            "h264", "yuv420p", "aac"):
        raise ValueError("Expected H.264, yuv420p and AAC")
    if int(video["nb_frames"]) != FRAMES or Fraction(video["avg_frame_rate"]) != FPS:
        raise ValueError("Unexpected frame count or rate")
    if any(abs(float(s["duration"]) - SECONDS) > 1 / FPS for s in (video, sound)):
        raise ValueError("Wrong audio or picture duration")
    delay, similarity = alignment(reference, audio(movie))
    delay += float(sound["start_time"]) - float(video["start_time"])
    print(f"{movie.name}  {dimensions}  {FRAMES} frames  "
          f"music delay {1000 * delay:+.2f} ms  correlation {similarity:.4f}", flush=True)
    if abs(delay) > .5 / FPS or similarity < .90:
        raise ValueError("Check the source, start time and audio sync")


def screen(args, study, portrait, reference):
    stem = study + ("-portrait" if portrait else "")
    movie = args.movies / (stem + ".mp4")
    if not movie.is_file():
        raise ValueError("Movie missing")
    inspect_movie(movie, portrait, reference)
    directory = args.out / stem
    directory.mkdir(parents=True, exist_ok=True)
    cuts = directory / "events.json"
    cuts.write_text(json.dumps(events(study)), encoding="utf-8")
    subprocess.run([
        sys.executable, "-X", "utf8", str(args.look), str(movie),
        "--events", str(cuts), "--out", str(directory), "--frames", "24",
        "--expect", str(SECONDS), "--expect-audio", "--strict",
    ], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movies", type=Path)
    parser.add_argument("recording", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--study", choices=CUTS, action="append",
                        help="Check just this pair, repeatable. Default is the original six.")
    parser.add_argument("--start", type=float, default=4.0)
    parser.add_argument("--look", type=Path, default=LOOK)
    args = parser.parse_args()
    if not args.movies.is_dir() or not args.recording.is_file() or not args.look.is_file():
        parser.error("Choose the local movie folder, original recording and installed look.py")
    if args.out.resolve().is_relative_to(args.movies.resolve()):
        parser.error("Keep review files outside the Studio media directory")
    if not np.isfinite(args.start) or args.start < 0:
        parser.error("Use a nonnegative start time in seconds")
    try:
        reference = audio(args.recording.resolve(), args.start)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.error(f"Could not read the reference excerpt ({exc})")
    failures = 0
    studies = tuple(dict.fromkeys(args.study or ORIGINALS))
    for study in studies:
        for portrait in (False, True):
            try:
                screen(args, study, portrait, reference)
            except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
                print(study, "portrait" if portrait else "wide", exc, file=sys.stderr)
                failures += 1
    if failures:
        raise SystemExit(f"{failures} previews need attention")
    print(f"{2*len(studies)} movies passed technical checks. Inspect the sheets and play each cut.")


if __name__ == "__main__":
    main()
