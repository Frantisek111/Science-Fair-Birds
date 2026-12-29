"""Rank picture changes inside each camera take of a complete private MP4."""
import argparse
import ctypes
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
from statistics import median
import subprocess

import numpy as np

import edit
import watch


PROJECT = Path(__file__).resolve().parents[1]
SAMPLES = 160 * 67  # Same area-averaged 8-bit grey image as assemble.audit.
REPEAT = .005


def private(path):
    """Keep local paths outside the checkout, including resolved junctions."""
    def local_drive(candidate):
        # Removable, fixed or RAM disk. Check before following the path too.
        return (not candidate.drive.startswith("\\\\")
                and ctypes.windll.kernel32.GetDriveTypeW(candidate.anchor) in (2, 3, 6))

    if not local_drive(path.absolute()):
        raise ValueError("Choose a local Windows drive")
    resolved = path.resolve()
    if not local_drive(resolved) or resolved.is_relative_to(PROJECT):
        raise ValueError("Use private local Windows folders outside the checkout")
    return resolved


def screening(path, reel):
    timeline = edit.read(path)
    audit_path = private(reel/"audit.json")
    if audit_path.parent != reel:
        raise ValueError("Keep the assembly audit beside the screening movie")
    audit = json.loads(audit_path.read_text(encoding="utf-8-sig"))
    if (audit["map_hash"] != sha256(path.read_bytes()).hexdigest()
            or type(timeline["frames"]) is not int
            or audit["ids"] != list(edit.BOARD) or audit["start"] != 0
            or audit["pictures"] != timeline["frames"]):
        raise ValueError("Use the complete reel and its exact original edit map")
    _, cuts = watch.programme(timeline, audit)
    name = audit["movie"]
    if Path(name).name != name or ":" in name or Path(name).suffix.lower() != ".mp4":
        raise ValueError("Choose the assembled MP4 in the reel folder")
    movie = private(reel/name)
    if movie.parent != reel or not movie.is_file():
        raise ValueError("Missing local screening movie")

    size = audit["width"], audit["height"]
    width, height = size
    recipes = audit["recipes"]
    stage = recipes[audit["ids"][0]]["stage"]
    if (stage not in ("animatic", "master") or width < 320 or width % 320
            or height*160 != width*67 or (stage == "master" and size != edit.SIZE)):
        raise ValueError("Check animatic or native scope geometry")
    scenes = [edit.scene(timeline, sid) for sid in audit["ids"]]
    for shot in scenes:
        row = recipes[shot.id]
        layout = (row["shot"], row["first"], row["frames"], row["stage"],
                  row["width"], row["height"], row["depth"])
        if type(shot.start) is not int or layout != (
                shot.id, shot.start, shot.n, stage, *size, 16 if stage == "master" else 8):
            raise ValueError(f"Check the render receipt for {shot.id}")
    return movie, size, scenes, [c["frame"] for c in cuts], timeline["frames"]


def probe(movie, size, count):
    """MP4 packets can be in coding order. Check the sorted presentation clock."""
    fields = ("stream=codec_name,pix_fmt,width,height,sample_aspect_ratio,avg_frame_rate,"
              "duration_ts,time_base,nb_frames:packet=pts")
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-f", "mov",
        "-select_streams", "v:0", "-show_entries", fields, "-of", "json", str(movie)
    ]))
    video, = info["streams"]
    if ((video["width"], video["height"]) != size or video["sample_aspect_ratio"] != "1:1"
            or video["codec_name"] != "h264" or video["pix_fmt"] != "yuv420p"):
        raise ValueError("The screening video format differs from the MP4 export")
    ticks = Fraction(video["time_base"]) * edit.FPS
    pts = sorted(int(p["pts"]) for p in info["packets"])
    if (Fraction(video["avg_frame_rate"]) != edit.FPS or int(video["nb_frames"]) != count
            or int(video["duration_ts"])*ticks != count or len(pts) != count
            or any(t*ticks != i for i, t in enumerate(pts))):
        raise ValueError("The video must cover every map picture once at 24 fps from zero")


def measure(stream, first, stop):
    """Discard both previous planes at each cut. Only short scalar lists survive."""
    light, steps, bridges = [], [], []
    older = previous = None
    for frame in range(first, stop):
        raw = stream.read(SAMPLES)
        if len(raw) != SAMPLES:
            raise ValueError(f"Incomplete decode at global picture {frame}")
        plane = np.frombuffer(raw, dtype=np.uint8).astype(np.int16)
        light.append(float(plane.mean()))
        if previous is not None:
            steps.append(float(np.abs(plane-previous).mean()))
        if older is not None:
            bridges.append(float(np.abs(plane-older).mean()))
        older, previous = previous, plane
    return light, steps, bridges


def signals(light, steps, bridges):
    """Yield the affected picture, score and context in segment coordinates."""
    for i, bridge in enumerate(bridges, 1):
        a, b, c = light[i-1:i+2]
        if (b-a)*(b-c) > 0:
            yield "Brightness reversal", i, min(abs(b-a), abs(b-c)), (
                f"mean grey {a:.3f} -> {b:.3f} -> {c:.3f}")
        left, right = steps[i-1:i+1]
        excess = min(left, right) - bridge
        if excess > 0:
            yield "Picture return", i, excess, (
                f"in {left:.4f}, out {right:.4f}, across {bridge:.4f}")

    start = None
    for j, step in enumerate(steps):
        # Edge j arrives at picture j+1. Compare only other nearby edges.
        nearby = steps[max(0, j-6):j] + steps[j+1:j+7]
        if nearby and step > (base := median(nearby)):
            yield "Movement jump", j+1, step-base, (
                f"step {step:.4f}, median {base:.4f} over {len(nearby)} neighbours")
        if step < REPEAT:
            if start is None:
                start = j
            if j+1 == len(steps) or steps[j+1] >= REPEAT:
                yield "Repeated run", start, j+2-start, (
                    f"pictures, largest step {max(steps[start:j+1]):.5f}")
                start = None


def review(stream, size, scenes, cuts, count):
    ranks = {k: [] for k in ("Brightness reversal", "Picture return",
                              "Movement jump", "Repeated run")}
    summary = ["Shot Part   Local      Global       Mean grey first -> last [min, max]   Local cues"]
    cursor = pairs = triples = 0
    starts = []
    for shot in scenes:
        edges = (0, *shot.cuts, shot.n)
        for part, (a, b) in enumerate(zip(edges, edges[1:])):
            first, stop = shot.start+a, shot.start+b
            if first != cursor or stop <= first:
                raise ValueError(f"Non-contiguous camera range in {shot.id}")
            starts.append(first)
            light, steps, bridges = measure(stream, first, stop)
            cursor += len(light)
            pairs += len(steps)
            triples += len(bridges)
            cues = " ".join(f"{key}={i}" for key, i in shot.events.items() if a <= i < b)
            summary.append(f"{shot.id:<4} {part:>3}   {a:>3}-{b-1:<3}   {first:>4}-{stop-1:<4}   "
                           f"{light[0]:6.2f} -> {light[-1]:6.2f} "
                           f"[{min(light):6.2f}, {max(light):6.2f}]   {cues}".rstrip())
            for kind, i, score, detail in signals(light, steps, bridges):
                if kind == "Repeated run":
                    detail += f", ends at local {a+i+score-1}, global {first+i+score-1}"
                ranks[kind].append((-score, first+i, shot.id, part, a+i, detail))

    bounds = [0, *cuts, count]
    if (cursor != count or starts != bounds[:-1] or pairs != count-len(starts)
            or triples != sum(max(0, b-a-2) for a, b in zip(bounds, bounds[1:]))):
        raise ValueError("Coverage differs from the mapped camera segments")
    if stream.read(1):
        raise ValueError("Extra decoded picture data beyond the edit")
    lines = [f"{size[0]} x {size[1]} | {cursor} pictures at {edit.FPS} fps "
             f"({cursor/edit.FPS:.3f} s) | {len(starts)} segments",
             f"{pairs} adjacent pairs | {triples} centred triples | zero-based inclusive ranges",
             "Cut starts (global) | " + " ".join(map(str, cuts)), "", *summary,
             "", "Top eight per category plus the strongest example in each unlisted segment."]
    for kind, rows in ranks.items():
        lines += ["", f"{kind} ({len(rows)} candidates)", "    Score  Shot Part Local Global  Evidence"]
        seen = set()
        for index, (negative, frame, sid, part, local, detail) in enumerate(sorted(rows)):
            if index < 8 or (sid, part) not in seen:
                score = f"{-negative:9d}" if kind == "Repeated run" else f"{-negative:9.4f}"
                lines.append(f"{score}  {sid:<4} {part:>3} {local:>5} {frame:>6}  {detail}")
                seen.add((sid, part))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("map", "reel", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("Use the owner's Windows screening workstation")
    reel, dest = private(args.reel), private(args.out)
    if dest.exists() or dest.is_relative_to(reel):
        parser.error("Choose a fresh private directory separate from the reel")
    movie, size, scenes, cuts, count = screening(private(args.map), reel)
    probe(movie, size, count)
    command = [
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "file,pipe",
        "-f", "mov", "-threads", "2", "-i", str(movie), "-map", "0:v:0", "-an",
        "-filter_threads", "1", "-vf", "scale=160:67:flags=area,format=gray",
        "-fps_mode", "passthrough", "-threads:v", "1", "-f", "rawvideo", "pipe:1"
    ]
    with subprocess.Popen(command, stdout=subprocess.PIPE) as process:
        try:
            lines = review(process.stdout, size, scenes, cuts, count)
        except BaseException:
            process.kill()
            raise
        if process.wait():
            raise subprocess.CalledProcessError(process.returncode, command)
    dest.mkdir(parents=True, exist_ok=False)
    report = dest/"continuity.txt"
    with report.open("x", encoding="utf-8") as file:
        file.write("\n".join(lines)+"\n")
    print(*lines[:2], report, sep="\n")


if __name__ == "__main__":
    main()
