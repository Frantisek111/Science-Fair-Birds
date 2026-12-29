"""Fit the owner's private time-coded lines and a continuous recording to MapV2."""
import argparse
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import edit
import listen
import mix
import type_design


HERE = Path(__file__).resolve().parent
START = 800
END = 120 * edit.FPS
# Caption input stays outside the repository. The numbers describe page breaks
# after tokens, interior timing targets and maximum exposure in milliseconds.
# Long spaces after a short phrase are intentional.
PAGES = {
    1: ((2, 5), (1050, 2720), 4490),
    2: ((4,), (1550,), 3590),
    3: ((3,), (1280,), 3120),
    5: ((2,), (1160,), 2140),
    6: ((3,), (1590,), 3740),
    8: ((2,), (450,), 1270),
    13: ((), (), 860),
    14: ((2,), (870,), 3010),
    16: ((2,), (1010,), 2730),
    17: ((3,), (1240,), 2710),
    18: ((), (), 590),
    19: ((3, 6), (1190, 2410), 4510),
}
KINDS = (1, 2, 3, 2, 5, 6, 5, 8, 1, 2, 3, 2, 13, 14, 14,
         16, 17, 18, 19, 1, 2, 3, 2, 1, 2, 3, 2, 13, 14, 2)


def frame(ms):
    """Nearest picture to a source timestamp. Half-picture ties go forward."""
    return (ms * (edit.RATE // 1000) - START + edit.SAMPLES // 2) // edit.SAMPLES


def source_sample(timeline, sid, name):
    ctx = edit.scene(timeline, sid)
    return timeline["start_sample"] + (ctx.start + ctx.event(name)) * edit.SAMPLES


def read_lines(path):
    lines = []
    for i, row in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        match = re.fullmatch(r"\[(\d\d):([0-5]\d)\.(\d{2})\] (.+)", row)
        if not match or not match[4].isprintable() or not match[4].split():
            raise ValueError(f"Check the private line format at row {i}")
        stamp = 60000 * int(match[1]) + 1000 * int(match[2]) + 10 * int(match[3])
        if lines and stamp <= lines[-1][0]:
            raise ValueError(f"Check the order of line {i}")
        lines.append((stamp, match[4].split()))
    if (len(lines) != len(KINDS) or (lines[0][0], lines[-1][0]) != (40, 116150)
            or sum(len(words) for _, words in lines) != 194):
        raise ValueError("Select the complete owner-supplied 30-line file")
    for i, (_, words) in enumerate(lines):
        if words != lines[KINDS[i]-1][1]:
            raise ValueError(f"Check transcription of repeated line {i+1}")
    return lines


def programme(old, lines):
    """Retain the tested action offsets, extending dawn, visits and the last take."""
    if (old["start_sample"], old["frames"]) != (68800, 2640):
        raise ValueError("Use the original MapV1 as the action reference")

    def line(number):
        return frame(lines[number-1][0])

    # Keep the 50-picture notification and 48-picture entry intact. The four
    # surrounding cuts fall on new vocal entries in the owner's timing file.
    starts = [0, line(3), 348, 468, 609, 755, 943, 1094, 1256,
              line(19), line(20)-50, line(20), line(21)-48, line(21),
              line(22), line(23), line(26), END]
    rows = []
    for prior, a, b in zip(old["scenes"], starts[:-1], starts[1:], strict=True):
        item = dict(prior, start=a, n=b-a)
        if item["id"] == "02":
            item["cuts"] = [line(4)-a]
        if item["id"] == "12":
            release = line(28)-a
            item["events"] = dict(depart=release, title=release+95)
            item["cuts"] = [release+79]
        rows.append(item)
    clock = dict(fps=edit.FPS, rate=edit.RATE, frames=END, start_sample=START,
                 scenes=rows, version="MapV2", edge_fade_samples=[480, 5760])
    edit.validate(clock)
    for sid, event in (("04", "launch"), ("05", "contact"), ("06", "bite"),
                       ("07", "capture"), ("08", "notice"), ("08", "tap"), ("09", "key")):
        if source_sample(old, sid, event) != source_sample(clock, sid, event):
            raise ValueError(f"Lost the source timing of {event}")
    if source_sample(clock, "05", "contact") != 1364800:
        raise ValueError("Check the measured landing accent")
    return clock


def inside(number, stamp, target, lead, readings, attacks):
    """Choose a phrase change. The supplied line start is always fixed."""
    at = stamp + target
    if number == 8:
        # Preserve the measured word spanning the wide and claw cameras.
        return frame(at), "screened"
    key = listen.normalized(lead)
    hits = [round(a*1000) for a, _, token, quality in readings
            if quality >= .75 and listen.normalized(token) == key
            and abs(round(a*1000)-at) <= 260]
    if hits:
        return frame(min(hits, key=lambda x: abs(x-at))), "local match"
    # Interior page turns are editorial. Let a nearby recorded accent influence
    # their position by at most two pictures. Never synthesize a lyric or alter
    # the owner's line stamps based on these attacks.
    center = frame(at)
    hz = listen.cue.HZ

    def weight(i):
        j = (START + i*edit.SAMPLES)*hz//edit.RATE
        return max(attacks[j-1:j+2]) - .115*(i-center)**2

    return max(range(center-2, center+3), key=weight), "edit"


def compose(lines, readings, attacks):
    rows = []
    for idx, (stamp, words) in enumerate(lines):
        number = idx + 1
        cuts, targets, exposure = PAGES[KINDS[idx]]
        # See LINE-CHECK.md for the source-boundary estimates. Allow a longer
        # sung tail in 14 and 29 while leaving a gap before the next start.
        exposure = {12: 3010, 14: 3900, 23: 3200, 27: 4100,
                    29: 3900, 30: 3700}.get(number, exposure)
        first = frame(stamp)
        stop = min(frame(stamp + exposure), frame(lines[number][0]) if number < len(lines) else END)
        times = [(first, "owner")]
        for split, ms in zip(cuts, targets, strict=True):
            times.append(inside(number, stamp, ms, words[split], readings, attacks))
        times.append((stop, None))
        indices = (0, *cuts, len(words))
        for j, (a, b) in enumerate(zip(indices, indices[1:])):
            pos, rule = times[j]
            last = times[j+1][0]
            if last-pos < 9 or not a < b or not 0 <= pos < last <= END:
                raise ValueError(f"Check the hold or break on line {number}")
            # type_design takes the ceiling. Round down to the integer ms
            # immediately before the intended frame, including at a cut.
            rows.append(dict(text=" ".join(words[a:b]), startMs=pos*1000//edit.FPS,
                             endMs=last*1000//edit.FPS, first=pos, stop=last, via=rule,
                             line=number, page=j+1, pageBreakAfter=True))
    return rows


def inspect(folder, clock, lines, rows):
    """Read back via the actual Blender typography parser and camera sections."""
    phrases = type_design.phrases(folder/"words.json", edit.FPS)
    previous = 0
    markers = list(edit.markers(clock))
    spans = {sid: [] for sid in edit.BOARD}
    for phrase, row in zip(phrases, rows, strict=True):
        if ((phrase.first, phrase.stop, " ".join(phrase.words))
                != (row["first"], row["stop"], row["text"]) or phrase.first < previous):
            raise ValueError("A private page changed during the Blender readback")
        previous = phrase.stop
        markers.append((phrase.first, f'Line {row["line"]:02d} / {row["page"]}'))
        coverage = 0
        for sid in edit.BOARD:
            ctx = edit.scene(clock, sid)
            for a, b in type_design.sections(ctx, phrase):
                coverage += b-a
                spans[sid].append([a, b, (a+b-1)//2, row["line"], row["page"]])
        if coverage != phrase.stop-phrase.first:
            raise ValueError("A camera cut interrupted the text coverage")
    offsets = []
    for i, (stamp, tokens) in enumerate(lines, 1):
        line = [r for r in rows if r["line"] == i]
        error = START + line[0]["first"]*edit.SAMPLES - stamp*(edit.RATE//1000)
        if (abs(error) > edit.SAMPLES//2
                or " ".join(r["text"] for r in line).split() != tokens):
            raise ValueError(f"Check the exact tokens and line start at {i}")
        offsets.append(error)
    if not all(spans.values()):
        raise ValueError("Reconsider the camera timing for an uncovered shot")
    (folder/"sections.json").write_text(json.dumps(spans, indent=2), encoding="utf-8")
    with (folder/"markers.csv").open("x", encoding="utf-8", newline="") as output:
        table = csv.writer(output)
        table.writerow(["Frame", "Blender frame", "Seconds", "Marker"])
        for position, title in sorted(markers):
            table.writerow([position, position+1, f"{position/edit.FPS:.6f}", title])
    return max(map(abs, offsets)), sum(map(len, spans.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("map", "lines", "voice", "music", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("Use the owner's Windows editing workstation")
    dest = args.out.resolve()
    for path in vars(args).values():
        if path.resolve().is_relative_to(HERE.parent) or path.resolve().drive.startswith("\\\\"):
            parser.error("Use private local media outside the checkout")
    if dest.exists():
        parser.error("Select a fresh private map directory")
    lines = read_lines(args.lines)
    clock = programme(edit.read(args.map), lines)
    clock["line_source_sha256"] = sha256(args.lines.read_bytes()).hexdigest()
    # Use the same decoded window as mix.stems. The accent check reads the
    # original recording from zero and uses the first audio stream alone.
    audio = mix.decode(args.music, START, START+END*edit.SAMPLES)
    if len(audio) != 5760000:
        raise ValueError("Expected an uninterrupted two minutes of stereo sound")
    del audio
    attacks = listen.cue.accents(listen.samples(args.music))
    for sid, event in (("04", "launch"), ("05", "contact")):
        sample = source_sample(clock, sid, event)
        tick = sample*listen.cue.HZ//edit.RATE
        if attacks[tick] < max(attacks[tick-2:tick+3]):
            raise ValueError(f"Check the recorded accent for {event}")
        print(event, "source sample", sample, "accent", round(float(attacks[tick]), 5))
    rows = compose(lines, listen.recognized(args.voice), attacks)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        folder = Path(tmp)/"Clock"
        folder.mkdir()
        for name, value in (("edit", clock), ("words", rows)):
            (folder/(name+".json")).write_text(json.dumps(value, ensure_ascii=False, indent=2),
                                                encoding="utf-8")
        error, parts = inspect(folder, edit.read(folder/"edit.json"), lines, rows)
        folder.rename(dest)
    print("MapV2", END, "frames,", len(lines), "lines,", len(rows), "pages,", parts,
          "sections. Maximum line shift in samples", error)
    print("Interior page turns from local matches", sum(r["via"] == "local match" for r in rows))


if __name__ == "__main__":
    main()
