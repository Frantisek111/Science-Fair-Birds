"""Compare visible strokes with actual clean plates from the same V11 shot."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
from statistics import median
import struct
import subprocess

import numpy as np


def _digest(obj):
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256(raw.encode("utf-8")).hexdigest()


def _signature(path):
    digest = sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _file(folder, name):
    path = folder/name
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError("Keep the original file in its own study folder")
    return path


def _folder(root, name):
    name = Path(name)
    if (name.drive or name.root or ".." in name.parts or len(name.parts) < 2
            or name.parts[0] not in ("Tests", "Stills")):
        raise ValueError("Use the original relative V11 study folders")
    folder = root/name
    if folder.resolve(strict=True) != folder or not folder.is_dir():
        raise ValueError("Keep each study under V11")
    return folder


def _pair(home, root, printed, clean):
    if printed == clean:
        raise ValueError("Choose different folders for --lettered and --clean")
    lettered = _file(printed, "study.json").read_bytes()
    a = json.loads(lettered)
    b = json.loads(_file(clean, "study.json").read_bytes())
    if (not isinstance(a, dict) or a.get("words") is not True or "take" in a
            or not isinstance(a.get("lettering"), dict) or not isinstance(a.get("pair"), dict)):
        raise ValueError("Use the original lettered still exposure for --lettered")
    if (not isinstance(b, dict) or b.get("words") is not False
            or not isinstance(b.get("clean_of"), dict) or b.get("vocals_excluded") is not True):
        raise ValueError("Use its matching --clean-of exposure for --clean")
    common = ("clock", "project", "frame", "camera", "shutter", "exposure", "sharp",
              "denoise", "texture_limit")
    comparable = ("width", "height", "depth", "samples", "threshold")
    frame, settings, pages = a["frame"], a["settings"], a["lettering"]
    if (set(a["pair"]) != {"build", "linked", "exposure", "folder"}
            or any(len(value) != 64 or not set(value) <= set("0123456789abcdef")
                   for value in a["pair"].values())
            or len(pages["visible"]) != 1 or b["visible_pages"] != 0
            or b["excluded_pages"] != pages["pages"] or pages["pages"] < 1
            or b["code"] != _digest(a["code"]) or b["devices"] != _digest(a["devices"])
            or any(a[k] != b[k] for k in common)
            or any(settings[k] != b["settings"][k] for k in comparable)
            or a["clock"] != _signature(home/"Private"/"MapV2"/"edit.json")):
        raise ValueError("Require one private exposure and its matching clean print")
    page = pages["visible"][0]
    source = _folder(root, a["assembled_in"])
    name = a["kind"]+".blend"
    if (Path(name).name != name or ":" in name or not page["first"] <= frame < page["stop"]
            or a["pair"]["folder"] != _digest(printed.relative_to(root).as_posix().casefold())
            or b["folder"] != _digest(clean.relative_to(root).as_posix().casefold())
            or a["pair"]["build"] != _signature(_file(source, "study.json"))
            or a["project"] != _signature(_file(source, name))):
        raise ValueError("Check original exposure, frame or project")
    identity = {k: v for k, v in a.items()
                if k not in ("pair", "picture", "fresh_load_s", "render_seconds")}
    match = dict(a["pair"], receipt=sha256(lettered).hexdigest(), picture=a["picture"],
                 page=[page[k] for k in ("line", "part", "first", "stop")])
    if a["pair"]["exposure"] != _digest(identity) or b["clean_of"] != match:
        raise ValueError("The two receipts do not describe the same shot")
    paths = []
    for folder, info in ((printed, a), (clean, b)):
        png = _file(folder, f"{frame:06d}.png")
        if _signature(png) != info["picture"]:
            raise ValueError("A photographed plate changed")
        paths.append(png)
    return a, page, paths


def _image(path, w, h):
    # Pillow's normal RGB conversion drops the lower eight bits. Retain all
    # codes in this comparison with the same local FFmpeg used for the edit.
    with path.open("rb") as f:
        header = f.read(26)
    if (header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR"
            or struct.unpack(">IIBB", header[16:]) != (w, h, 16, 2)):
        raise ValueError("Check original RGB16 study gate")
    raw = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "file,pipe",
        "-f", "image2pipe", "-c:v", "png", "-i", str(path), "-frames:v", "1",
        "-an", "-f", "rawvideo", "-pix_fmt", "rgb48le", "pipe:1"])
    return np.frombuffer(raw, dtype="<u2").reshape(h, w, 3)


def _codes(ink, clean, x, y):
    box = np.s_[y-1:y+2, x-1:x+2]
    weights = np.array([.2126, .7152, .0722])/257.
    on, off = ink[box] @ weights, clean[box] @ weights
    return float(np.median(on-off)), float(np.median(off))


def _spread(values):
    if not values:
        return {"n": 0}
    return dict(n=len(values), low=round(min(values), 1),
                p10=round(float(np.percentile(values, 10)), 1), median=round(median(values), 1))


def _sample(page, ink, clean):
    h, w, _ = ink.shape
    l, b, r, t = page["bounds"]
    points = page["sites"]
    if (len(points) != page["rays"] or len(points) != 72
            or sum(flag for _, _, flag in points) != page["covered"]
            or not (l < r and b < t)):
        raise ValueError("Check saved stroke sampling and bounds")
    zones = [[] for _ in range(3)]
    zone_totals = [0]*3
    background, occluded, visible, clipped = [], [], [], 0
    for px, py, blocked in points:
        if not (l-.00001 <= px <= r+.00001 and b-.00001 <= py <= t+.00001
                and type(blocked) is bool):
            raise ValueError("Unexpected point outside the measured curve")
        zone = max(0, min(2, int(3*(px-l)/(r-l))))
        zone_totals[zone] += 1
        if not (0 <= px < 1 and 0 < py <= 1):
            clipped += 1
            continue
        x, y = int(px*w), int((1.-py)*h)
        if x < 1 or x >= w-1 or y < 1 or y >= h-1:
            clipped += 1
            continue
        delta, base = _codes(ink, clean, x, y)
        if blocked:
            occluded.append(delta)
        else:
            zones[zone].append(delta)
            visible.append(delta)
            background.append(base)
    # Control positions well outside the projected letter box. Other
    # reflections and sampling differences between the renders can persist.
    control = []
    for y in range(h//20, h, h//10):
        for x in range(w//32, w, w//16):
            if l-.05 < x/w < r+.05 and b-.07 < 1.-y/h < t+.07:
                continue
            if 1 <= x < w-1 and 1 <= y < h-1:
                control.append(abs(_codes(ink, clean, x, y)[0]))
    return dict(bounds=page["bounds"], rays=len(points), clipped=clipped,
                visible=_spread(visible), clean_background=_spread(background),
                hidden=_spread(occluded),
                thirds=[dict(all=n, **_spread(v)) for n, v in zip(zone_totals, zones)],
                off_letter_abs_p90=round(float(np.percentile(control, 90)), 1) if control else None)


def run():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("home", "lettered", "clean"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    if os.name != "nt" or not args.home.is_absolute():
        parser.error("Use the existing private Windows film root")
    home = args.home.resolve(strict=True)
    root = (home/"Film"/"V11").resolve(strict=True)
    if root.drive.startswith(chr(92)) or not root.is_relative_to(home):
        parser.error("Keep studies on the private workstation")
    try:
        a, page, paths = _pair(home, root, _folder(root, args.lettered), _folder(root, args.clean))
    except ValueError as exc:
        parser.error(str(exc))
    except (OSError, KeyError, TypeError, IndexError):
        parser.error("Check the two original study folders, their receipts and source files")
    w, h = (a["settings"][k] for k in ("width", "height"))
    if not (320 <= w <= 3840 and w % 320 == 0 and h == w*67//160):
        raise ValueError("Unsupported photographic gate")
    report = _sample(page, *(_image(path, w, h) for path in paths))
    report.update(frame=a["frame"], line=page["line"], part=page["part"],
                  age=a["frame"]-page["first"], remaining=page["stop"]-a["frame"])
    print(json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    run()
