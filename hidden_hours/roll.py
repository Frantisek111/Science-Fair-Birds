"""Render selected Windows camera projects sequentially, with local progress logs."""
import argparse
from collections import deque
from datetime import datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
from time import perf_counter

import edit


HERE = Path(__file__).resolve().parent
RENDER = HERE/"render.py"
GIB = 1024**3


def digest(path):
    with path.open("rb") as file:
        value = sha256()
        for block in iter(lambda: file.read(1 << 20), b""):
            value.update(block)
    return value.hexdigest()


def _read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _reviewed_cameras(args, clock):
    """Require a full animatic even for a partial master selection."""
    if not args.review:
        raise ValueError("Select the reviewed animatic audit")
    proof = _read(args.review)
    if (not isinstance(proof, dict) or proof.get("pictures") != clock["frames"]
            or proof.get("ids") != list(edit.BOARD) or proof.get("fps") != edit.FPS
            or proof.get("map_hash") != digest(args.map)
            or not isinstance(proof.get("recipes"), dict)):
        raise ValueError("The animatic audit must cover this entire edit")
    receipts = proof["recipes"]
    for sid in edit.BOARD:
        row = receipts.get(sid)
        if not isinstance(row, dict) or row.get("stage") != "animatic":
            raise ValueError(f"Missing animatic receipt for camera {sid}")
    return receipts


def _program(args, clock):
    if len(set(args.ids)) != len(args.ids):
        raise ValueError("Choose each camera once")
    reviewed = None
    if args.stage == "master":
        reviewed = _reviewed_cameras(args, clock)
        if args.width and args.width != edit.SIZE[0]:
            raise ValueError("Master cameras use the full scope gate")
    width = args.width or (edit.SIZE[0] if args.stage == "master" else 1280)
    if width < 320 or width % 320:
        raise ValueError("Use a positive multiple of 320 for the preview width")
    count = args.samples if args.samples is not None else (20 if args.stage == "master" else 6)
    samples = dict.fromkeys(args.ids, count)
    for spec in args.quality:
        sid, sep, n = spec.partition("=")
        if not sep or sid not in samples:
            raise ValueError("Set a selected shot's samples as ID=number")
        samples[sid] = int(n)
    if min(samples.values()) < 1:
        raise ValueError("Sample counts must be positive")
    profile = dict(stage=args.stage, width=width, height=width*67//160,
                   depth=16 if args.stage == "master" else 8,
                   recipe=digest(RENDER), clock=digest(HERE/"edit.py"))
    jobs = []
    for sid in edit.BOARD:
        if sid in samples:
            ctx = edit.scene(clock, sid)
            path = args.shots/(sid+".blend")
            spec = dict(**profile, shot=sid, first=ctx.start, frames=ctx.n,
                        source=digest(path), samples=samples[sid])
            if reviewed is not None:
                # The two passes share the camera, frame range and scripts.
                # Resolution, bit depth and sample caps belong to each pass.
                row = reviewed[sid]
                shared = ("shot", "first", "frames", "source", "recipe", "clock")
                changed = [key for key in shared
                           if type(row.get(key)) is not type(spec[key]) or row[key] != spec[key]]
                if changed:
                    raise ValueError(f"Camera {sid} differs from the reviewed animatic "
                                     f"({', '.join(changed)}). Check the selected files and audit.")
            jobs.append((path, spec))
    return jobs


def _frames(root, spec):
    """Compare the signed camera and all existing PNG envelopes before resuming."""
    directory = root/spec["shot"]
    receipt = directory/"recipe.json"
    if not receipt.exists():
        if any(directory.glob("*.png")):
            raise ValueError(f"{directory.name} has pictures without a render receipt")
        return 0, 0
    actual = _read(receipt)
    different = [key for key, value in spec.items() if actual.get(key) != value]
    if different:
        raise ValueError(f"Use a new folder for {directory.name}. Changed {different}")
    n = size = 0
    shape = struct.pack(">IIBB", spec["width"], spec["height"], spec["depth"], 2)
    for i in range(spec["first"], spec["first"]+spec["frames"]):
        picture = directory/f"{i:06}.png"
        if not picture.is_file() or picture.stat().st_size < 72:
            continue
        with picture.open("rb") as file:
            header = file.read(26)
            file.seek(-12, 2)
            if (header[:8] == b"\x89PNG\r\n\x1a\n" and header[12:] == b"IHDR"+shape
                    and file.read() == b"\0\0\0\0IEND\xaeB\x60\x82"):
                n += 1
                size += file.tell()
    return n, size


def _camera(args, source, spec, log):
    command = [str(args.blender), "--background", "--factory-startup", "--disable-autoexec",
               "--python-exit-code", "1", str(source), "--python", str(RENDER), "--",
               "--stage", spec["stage"], "--width", str(spec["width"]), "--samples",
               str(spec["samples"]), "--out", str(args.out)]
    tail = deque(maxlen=32)
    with log.open("x", encoding="utf-8") as file:
        with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, encoding="utf-8", errors="replace") as job:
            try:
                for line in job.stdout:
                    file.write(line)
                    tail.append(line)
                    if line.startswith(("Picture ", "OptiX ", "Complete ", "Error:")):
                        print(line.rstrip(), flush=True)
                        file.flush()
            except BaseException:
                if job.poll() is None:
                    job.terminate()
                raise
        if job.returncode:
            print("".join(tail), flush=True)
            raise RuntimeError(f"Camera {spec['shot']} stopped. Check {log.name}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("blender", "map", "shots", "out"):
        p.add_argument("--"+name, type=Path, required=True)
    p.add_argument("--stage", choices=("animatic", "master"), required=True)
    p.add_argument("--review", type=Path, help="Complete screening audit.json before mastering")
    p.add_argument("--ids", nargs="+", choices=list(edit.BOARD), default=list(edit.BOARD))
    p.add_argument("--width", type=int)
    p.add_argument("--samples", type=int)
    p.add_argument("--quality", nargs="+", default=[], help="Per-shot sample cap as 05=32")
    p.add_argument("--plan", action="store_true", help="Inspect prior receipts without rendering")
    args = p.parse_args()
    if os.name != "nt" or not args.blender.is_file() or args.blender.name.lower() != "blender.exe":
        p.error("Select the installed Windows Blender executable")
    for field in ("blender", "map", "shots", "out"):
        path = getattr(args, field).resolve()
        if field != "blender" and path.is_relative_to(HERE.parent):
            p.error("Use private Windows project folders")
        setattr(args, field, path)
    jobs = _program(args, edit.read(args.map))
    counts = [_frames(args.out, spec)[0] for _, spec in jobs]
    total = sum(spec["frames"] for _, spec in jobs)
    pending = total-sum(counts)
    print("Selected", len(jobs), "cameras,", total, "pictures,", pending, "remaining", flush=True)
    for (_, spec), n in zip(jobs, counts):
        print(spec["shot"], f"{n}/{spec['frames']}", spec["width"], "px",
              spec["samples"], "samples", flush=True)
    if args.plan:
        return
    logdir = args.out/"Logs"/datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    logdir.mkdir(parents=True)
    done = 0
    start = perf_counter()
    for (source, spec), prior in zip(jobs, counts):
        sid = spec["shot"]
        began = perf_counter()
        if prior < spec["frames"]:
            free = shutil.disk_usage(args.out).free
            print("Starting", sid, "free GiB", round(free/GIB, 1), flush=True)
            _camera(args, source, spec, logdir/(sid+".log"))
        count, size = _frames(args.out, spec)
        if count != spec["frames"]:
            raise ValueError(f"Camera {sid} has {count} completed pictures. Resume before editing")
        done += count-prior
        elapsed = perf_counter()-start
        record = dict(shot=sid, pictures=count, new=count-prior, bytes=size,
                      seconds=round(perf_counter()-began, 3), remaining=pending-done,
                      estimate_seconds=round(elapsed*(pending-done)/done) if done else None,
                      free_gib=round(shutil.disk_usage(args.out).free/GIB, 2))
        with (logdir/"completed.jsonl").open("a", encoding="utf-8") as out:
            out.write(json.dumps(record)+"\n")
        print("Checked", json.dumps(record), flush=True)
    print("All selected pictures accounted for", total, "new", done, flush=True)


if __name__ == "__main__":
    main()
