"""Corroborate source-relative word times locally. No text goes to stdout."""
import argparse
from dataclasses import dataclass
import json
import math
import os
from pathlib import Path
import re
from statistics import median
import subprocess


@dataclass(frozen=True)
class Word:
    source: int
    text: str
    start: int
    end: int
    score: float

    @property
    def key(self):
        return re.sub(r"[^a-z0-9]", "", self.text.casefold())


def clean(words, duration):
    """Reject malformed spans and repeated runs inside a single reading."""
    excluded = set()
    keys = [w.key for w in words]
    for size in range(1, 7):
        for i in range(len(words) - 3 * size + 1):
            if keys[i:i+size] * 3 == keys[i:i+3*size]:
                excluded.update(range(i, i + 3*size))
    for i, w in enumerate(words):
        if (i not in excluded and w.key and len(w.text.split()) == 1
                and 0 <= w.start < w.end <= duration
                and 60 <= w.end - w.start <= 1400 and .35 <= w.score <= 1):
            yield w


def nearby(a, b):
    return (abs(a.start - b.start) <= 200 and abs(a.end - b.end) <= 320
            and min(a.end, b.end) - max(a.start, b.start)
            >= .35 * min(a.end - a.start, b.end - b.start))


def consensus(words):
    candidates = []
    for seed in words:
        # A window can cast only one vote. A near repeat is not a second source.
        close = sorted((w for w in words if nearby(seed, w)),
                       key=lambda w: abs(w.start-seed.start) + abs(w.end-seed.end))
        votes = {}
        for w in close:
            votes.setdefault(w.source, w)
        group = [w for w in votes.values() if w.key == seed.key]
        score = median(w.score for w in group)
        # Require a fresh reading even when both earlier passes agree.
        if (len(group) < 2 or not any(w.source >= 2 for w in group)
                or len(group) * 3 < 2 * len(votes) or score < .65):
            continue
        if len(group) == 2 and (score < .80 or min(w.score for w in group) < .6):
            continue
        if all(w.source >= 2 for w in group) and len(group) < 3:
            continue
        first = round(median(w.start for w in group))
        last = round(median(w.end for w in group))
        best = max(group, key=lambda w: w.score)
        candidates.append((len(group), score, Word(-1, best.text, first, last, score)))
    accepted = []
    for _, _, w in sorted(candidates, key=lambda c: c[:2], reverse=True):
        if any((w.start < old.end and old.start < w.end)
               or (w.key == old.key and abs(w.start-old.start) < 220)
               for old in accepted):
            continue
        accepted.append(w)
    return sorted(accepted, key=lambda w: w.start)


def windows(model, samples, rate):
    # Shift the speech-band windows by three seconds. No previous text is fed back.
    source = 2
    for signal, shift in zip(samples, (0, 3)):
        for start in range(shift, len(signal)//rate, 6):
            chunk = signal[start*rate:(start+16)*rate]
            if len(chunk) < 4*rate:
                break
            segments, _ = model.transcribe(
                chunk, language="en", word_timestamps=True, temperature=0,
                beam_size=3, condition_on_previous_text=False, vad_filter=False)
            words = []
            for segment in segments:
                if segment.no_speech_prob > .65 or segment.compression_ratio > 2.4:
                    continue
                for w in segment.words or ():
                    if w.end > len(chunk)/rate or w.start < 0:
                        continue
                    words.append(Word(source, w.word.strip(), round((start+w.start)*1000),
                                      round((start+w.end)*1000), w.probability))
            yield words
            source += 1
            print("Windows checked", source-2, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("recording", "model", "first", "second", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if os.name != "nt" or args.out.exists():
        parser.error("Use a fresh private destination on the Windows review PC")
    if not all((args.model / f).is_file() for f in
               ("model.bin", "config.json", "tokenizer.json", "vocabulary.txt")):
        parser.error("Point to the complete cached snapshot directory")
    if args.first.samefile(args.second) or not args.recording.is_file():
        parser.error("Use the recording and two distinct earlier readings")
    os.environ["HF_HUB_OFFLINE"] = "1"
    import numpy as np
    from faster_whisper import WhisperModel

    rate = 16000
    signals = []
    for filters in ("anull", "pan=mono|c0=0.5*c0+0.5*c1,highpass=f=150,lowpass=f=5000"):
        data = subprocess.check_output([
            "ffmpeg", "-nostdin", "-v", "error", "-i", str(args.recording),
            "-map", "0:a:0", "-vn", "-af", filters, "-ac", "1",
            "-ar", str(rate), "-f", "f32le", "-"])
        signals.append(np.frombuffer(data, dtype="<f4").copy())
    duration = math.floor(len(signals[0]) * 1000 / rate)
    votes = []
    for idx, path in enumerate((args.first, args.second)):
        rows = json.loads(path.read_text(encoding="utf-8-sig"))
        prior = [Word(idx, r["text"].strip(), r["startMs"], r["endMs"], r["confidence"])
                 for r in rows]
        votes.extend(clean(prior, duration))
    model = WhisperModel(str(args.model.resolve()), device="cpu", compute_type="int8",
                         cpu_threads=6, num_workers=1, local_files_only=True)
    for part in windows(model, signals, rate):
        votes.extend(clean(part, duration))
    agreed = consensus(votes)
    confirmed, gaps = [], []
    cursor = 0
    for word in agreed:
        if cursor < word.start:
            gaps.append(dict(startMs=cursor, endMs=word.start))
        confirmed.append(dict(text=word.text, startMs=word.start, endMs=word.end,
                              confidence=round(float(word.score), 5)))
        cursor = word.end
    if cursor < duration:
        gaps.append(dict(startMs=cursor, endMs=duration))
    args.out.mkdir(parents=True, exist_ok=False)
    for name, rows in (("confirmed", confirmed), ("unresolved", gaps)):
        with (args.out / (name + ".json")).open("x", encoding="utf-8") as out:
            json.dump(rows, out, ensure_ascii=False, indent=2, allow_nan=False)
    print("Confirmed rows", len(confirmed), "covered ms",
          sum(w.end-w.start for w in agreed), "duration ms", duration)


if __name__ == "__main__":
    main()
