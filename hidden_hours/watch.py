"""Use the installed MotionMaxxing and EveryInc tools to inspect the local reel."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import edit
import line_index


HERE = Path(__file__).resolve().parent
LOOK = Path.home()/".codex/skills/motionmaxxing/scripts/look.py"


def programme(timeline, audit):
    """Derive every numbered section and action from the same clock as the mix."""
    first = audit["start"]
    total = audit["pictures"]
    cursor = 0
    ranges, cuts, cues = [], [], []
    for sid in audit["ids"]:
        ctx = edit.scene(timeline, sid)
        a = ctx.start-first
        if a != cursor:
            raise ValueError(f"Unexpected playhead position at {sid}")
        ranges.append(dict(id="Shot-"+sid, label=ctx.label, first=a, count=ctx.n))
        for offset in (0, *ctx.cuts):
            pos = a+offset
            if pos > 0:
                cuts.append(dict(type="cut", frame=pos))
        for name, offset in ctx.events.items():
            pos = a+offset
            start = max(0, pos-edit.FPS)
            stop = min(total, pos+edit.FPS+1)
            label = name.capitalize()
            ranges.append(dict(id=f"{label}-{sid}", label=f"{sid} | {label}",
                               first=start, count=stop-start))
            cues.append(dict(shot=sid, event=name, frame=pos, sample=pos*edit.SAMPLES))
        cursor += ctx.n
    if cursor != total or audit["fps"] != edit.FPS or total < 1:
        raise ValueError("Check movie and programme length")
    if audit["sound"]["sample_count"] != total*edit.SAMPLES:
        raise ValueError("The mix does not cover this picture cut")
    near = [marker["sample"] for marker in cues if marker["event"] == "contact"]
    pad = [mark["local_sample"] for mark in audit["sound"]["cues"] if mark["cue"] == "Near pad"]
    if near != pad:
        raise ValueError("The near pad and the impact marker are out of sync")
    return (dict(width=audit["width"], height=audit["height"], fps=edit.FPS, frames=total,
                 ranges=ranges, events=cues), cuts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--map", type=Path, required=True)
    parser.add_argument("--reel", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--look", type=Path, default=LOOK)
    args = parser.parse_args()
    root = args.out.resolve()
    if (os.name != "nt" or root.is_relative_to(HERE.parent) or root.exists()
            or not args.look.is_file()):
        parser.error("Use a new private review folder and the installed Windows look.py")
    timeline = edit.read(args.map)
    audit = json.loads((args.reel/"audit.json").read_text(encoding="utf-8-sig"))
    if sha256(args.map.read_bytes()).hexdigest() != audit["map_hash"]:
        parser.error("Use the exact original edit map for this screening")
    movie = (args.reel/audit["movie"]).resolve()
    if (movie.parent != args.reel.resolve() or movie.suffix.lower() != ".mp4"
            or movie.is_relative_to(HERE.parent) or not movie.is_file()):
        parser.error("Choose the local MP4 screening folder")
    program, cuts = programme(timeline, audit)
    sections = line_index.read(args.map, timeline, audit)
    program["ranges"].extend(line_index.clips(sections, audit["pictures"]))
    entry, media, review = root/"Entry", root/"Player", root/"Look"
    root.mkdir(exist_ok=False, parents=True)
    for directory in (entry, media, review):
        directory.mkdir()
    # Keep only the rendered movie available to the loopback player.
    os.link(movie, media/"Picture.mp4")
    shutil.copyfile(HERE/"Viewer.tsx", entry/"Viewer.tsx")
    (entry/"Programme.ts").write_text(
        "export const programme = "+json.dumps(program, indent=2)+";\n", encoding="utf-8")
    events = root/"events.json"
    events.write_text(json.dumps(cuts, indent=2), encoding="utf-8")
    print("Edit cuts", [row["frame"] for row in cuts], "events", program["events"], flush=True)
    subprocess.run([
        sys.executable, "-X", "utf8", str(args.look), str(movie), "--events", str(events),
        "--out", str(review), "--frames", str(24 if program["frames"] < 480 else 48),
        "--expect", f"{program['frames']/edit.FPS:.6f}", "--expect-audio", "--strict"
    ], check=True)
    print("Review the contact and all cuts in the private player and inspect the sheets.")


if __name__ == "__main__":
    main()
