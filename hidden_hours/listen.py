"""Fit the camera cues to the student's local performance on the Windows PC."""
import argparse
import csv
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

import numpy as np

import edit

sys.path.insert(1, str(Path(__file__).resolve().parents[1] / "film"))
import cue


FPS = edit.FPS
STEP = cue.HZ // FPS


def recognized(path):
    """Accept the local transcript in Whisper seconds or Remotion milliseconds."""
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(data, dict):
        if "segments" in data:
            data = [w for s in data["segments"] for w in s.get("words", ())]
        else:
            data = data.get("words", data.get("captions", []))
    result = []
    for row in data:
        word = str(row.get("word", row.get("text", ""))).strip()
        if not word or not any(c.isalpha() for c in word):
            continue
        if "startMs" in row:
            start, end = float(row["startMs"])/1000, float(row["endMs"])/1000
        else:
            start, end = float(row["start"]), float(row["end"])
        if not (0 <= start < end and math.isfinite(end)):
            continue
        quality = row.get("probability", row.get("confidence", 1.))
        confidence = float(quality) if quality is not None else 1.
        result.append((start, end, word, confidence))
    if not result:
        raise ValueError("An offline word-level transcript with start and end times is required")
    return sorted(result)


def normalized(text):
    return re.sub(r"[^\w]+", "", text.casefold())


def confirm(words, second=None):
    """Compare only words from the local audio. Leave unresolved parts silent."""
    keep, review = [], []
    last = -1
    for a, b, text, quality in words:
        key = normalized(text)
        hit = None
        if second:
            hits = [(abs(a-c), index) for index, (c, d, other, q) in enumerate(second)
                    if index > last and abs(a-c) <= .63 and q >= .20
                    and key == normalized(other)]
            if hits:
                hit = min(hits)[1]
                last = hit
        reliable = (quality >= .34 and hit is not None) if second else quality >= .69
        reliable &= b-a <= 3.8 and len(text.split()) <= 3
        (keep if reliable else review).append((a, b, text))
    return keep, review


def samples(recording):
    return np.frombuffer(subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-i", str(recording), "-map", "0:a:0",
        "-ac", "1", "-ar", str(cue.RATE), "-f", "f32le", "-"
    ]), dtype="<f4")


def fit(pcm, words, seconds=110., start=None):
    """Search the recording at 1/120 s, then snap the shot boundaries at 24 fps."""
    if not np.isfinite(pcm).all() or pcm.size < 90*cue.RATE or abs(pcm).max() < 1.e-5:
        raise ValueError("Check for at least 90 seconds of audible music")
    length = min(round(seconds*FPS), math.floor(len(pcm)*FPS/cue.RATE))
    onsets = cue.accents(pcm)
    if cue.HZ % FPS or not 90*FPS <= length <= 120*FPS:
        raise ValueError("Check edit length or timing resolution")
    stop = len(onsets)-length*STEP
    if stop < 0:
        raise ValueError("The chosen section extends past the source")
    grid = np.arange(len(onsets))
    levels = np.sqrt(np.mean(pcm[:len(onsets)*cue.HOP].reshape(-1, cue.HOP)**2, axis=1))
    levels /= max(float(np.percentile(levels, 95)), 1.e-8)
    rms = np.convolve(levels, np.ones(30)/30, mode="same")
    vocal = np.zeros(len(onsets), dtype=float)
    for a, b, _ in words:
        vocal[round(a*cue.HZ):round(b*cue.HZ)] = 1.
    # Prefer entering and leaving in gaps. Favour a clear lift around the
    # landing, real words during flight and a little air for the final title.
    def at(sec):
        return int(round(sec*length/edit.LENGTH))*STEP

    def cover(candidates, left, right):
        c = np.r_[0., np.cumsum(vocal)]
        return (c[candidates+at(right)]-c[candidates+at(left)])/(at(right)-at(left))

    near = np.maximum.reduce([np.roll(onsets, k) for k in range(-2, 3)])
    if start is None:
        possible = grid[:stop+1]
        peak = possible+at(27)
        end = possible+length*STEP-1
        cut_offsets = [at(row[0]) for row in list(edit.BOARD.values())[1:]]
        energy = np.mean([near[possible+x] for x in cut_offsets], axis=0)
        score = (1.45*near[peak]+.72*energy + .54*(rms[peak+16]-rms[peak-23])
                 + .9*cover(possible, 21, 29) + .25*cover(possible, 0, 7)
                 + .22*cover(possible, 0, 110) - .56*cover(possible, 104, 110)
                 - 1.31*vocal[possible] - 1.51*vocal[end] - .15*rms[end])
        first = int(possible[np.argmax(score)])
    else:
        first = round(start*cue.HZ)
        if not 0 <= first <= stop:
            raise ValueError("Choose a start within the recording")

    def snap(frame, radius):
        positions = np.arange(frame-radius, frame+radius+1)
        offsets = first + positions*STEP
        # A strong kick at the contact is worth more than a nearby syllable.
        values = near[offsets]*.65 + onsets[offsets]*.35
        values -= .32*((positions-frame)/radius)**2
        return positions[np.argmax(values)]

    timeline = edit.plan(length/FPS, first*(edit.RATE//cue.HZ), snap)
    grip = edit.scene(timeline, "05")
    at_contact = first+(grip.start+grip.contact)*STEP
    timeline["contact_peak_delta_ms"] = round(
        (int(np.argmax(onsets[at_contact-2:at_contact+3]))-2)*1000/cue.HZ, 3)
    timeline["contact_onset"] = round(float(near[at_contact]), 5)
    return timeline


def excerpt(timeline, recognized_words):
    start = timeline["start_sample"]/edit.RATE
    duration = timeline["frames"]/FPS
    for a, b, text in recognized_words:
        if b <= start or a >= start+duration:
            continue
        lo = max(0, round(1000*(a-start)))
        hi = min(round(1000*duration), round(1000*(b-start)))
        if hi > lo:
            yield dict(text=text, startMs=lo, endMs=hi)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--music", type=Path, required=True)
    parser.add_argument("--words", type=Path, required=True)
    parser.add_argument("--compare", type=Path)
    parser.add_argument("--reviewed", action="store_true", help="Use an already vetted local word pass")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seconds", type=float, default=110.)
    parser.add_argument("--start", type=float)
    args = parser.parse_args()
    if os.name != "nt" or args.out.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        parser.error("Use a new private destination on the owner's Windows PC")
    first = recognized(args.words)
    if args.reviewed:
        kept, unresolved = [w[:3] for w in first], []
    else:
        kept, unresolved = confirm(first, recognized(args.compare) if args.compare else None)
    if not kept:
        raise ValueError("No matching words in the authorized passes")
    timeline = fit(samples(args.music), kept, args.seconds, args.start)
    words = list(excerpt(timeline, kept))
    held = list(excerpt(timeline, unresolved))
    if not words:
        raise ValueError("The chosen passage has no verified words")
    args.out.mkdir(exist_ok=False, parents=True)
    for name, value in (("edit", timeline), ("words", words), ("review", held)):
        (args.out/(name+".json")).write_text(json.dumps(value, ensure_ascii=False, indent=2),
                                             encoding="utf-8")
    with (args.out/"markers.csv").open("x", encoding="utf-8", newline="") as output:
        table = csv.writer(output)
        table.writerow(["Frame", "Blender frame", "Seconds", "Marker"])
        for offset, title in sorted(edit.markers(timeline)):
            table.writerow([offset, offset+1, f"{offset/FPS:.6f}", title])
    grip = edit.scene(timeline, "05")
    print("Edit", timeline["frames"], "frames. Start seconds", timeline["start_sample"]/edit.RATE)
    print("Contact offset", grip.start+grip.contact, "onset difference ms",
          timeline["contact_peak_delta_ms"])
    print("Word intervals used", len(words), "held for review", len(held))
    print("Words in 04-05", sum(edit.scene(timeline, "04").start <= w["startMs"]*.024
                                  < grip.start+grip.n for w in words))


if __name__ == "__main__":
    main()
