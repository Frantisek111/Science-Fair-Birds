"""Screen a contiguous part of the private edit, with an original effects stem."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

import numpy as np

import edit
import finish
import mix
from robin_cast import CREDIT


HERE = Path(__file__).resolve().parent
MODEL_CREDIT = " ".join(CREDIT.splitlines())


def digest(path):
    with path.open("rb") as file:
        return sha256_file(file)


def sha256_file(file):
    result = sha256()
    for block in iter(lambda: file.read(1024*1024), b""):
        result.update(block)
    return result.hexdigest()


def pictures(root, shots, scenes):
    """Keep global numbering, including an excerpt that starts after frame zero."""
    spec, last = None, scenes[0].start
    files, receipts = [], {}
    for ctx in scenes:
        folder = root/ctx.id
        receipt = json.loads((folder/"recipe.json").read_text(encoding="utf-8-sig"))
        match = (receipt["shot"], receipt["first"], receipt["frames"], receipt["source"])
        if match != (ctx.id, ctx.start, ctx.n, digest(shots/(ctx.id+".blend"))):
            raise ValueError(f"{ctx.id} does not match its saved project and clock")
        if last != ctx.start:
            raise ValueError("Choose consecutive chapters in their actual order")
        current = (receipt["width"], receipt["height"], receipt["depth"], receipt["stage"])
        if spec is not None and current != spec:
            raise ValueError("The chosen chapters use different frame formats")
        spec = current
        receipts[ctx.id] = receipt
        for j in range(ctx.start, ctx.start+ctx.n):
            path = folder/f"{j:06}.png"
            with path.open("rb") as image:
                # Check all headers here. The FFmpeg decoder checks the pixels.
                header = image.read(26)
                image.seek(-12, 2)
                if (header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR"
                        or struct.unpack(">IIBB", header[16:26]) != (*spec[:3], 2)
                        or image.read() != b"\0\0\0\0IEND\xaeB\x60\x82"):
                    raise ValueError(f"Incorrect or interrupted picture {ctx.id} {j}")
            files.append(path)
        last += ctx.n
    return files, spec, receipts


def encode(files, audio, movie, master, keyframes, grain=None):
    """A temporary hard link per picture keeps full-resolution storage bounded."""
    # Keep temporary links beside the source. Same-volume NTFS, no shell path
    # parsing, no source changes and no second copy of the full PNG sequence.
    with tempfile.TemporaryDirectory(prefix="assemble-", dir=files[0].parent.parent) as tmp:
        for i, source in enumerate(files):
            os.link(source, Path(tmp)/f"{i:06}.png")
        pixel = "yuv422p10le" if master else "yuv420p"
        # Images are full-range AgX display renders. Set the matrix explicitly
        # even for the short proof so low-resolution players don't use BT.601.
        filtering = (["-map", "0:v:0", "-vf",
                      finish.PLATE+f",format={pixel},setsar=1,{finish.SIGNAL}"]
                     if grain is None else
                     ["-filter_complex", finish.graph(len(files), grain, pixel),
                      "-map", "[graded]"])
        cmd = [
            "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n",
            "-framerate", str(edit.FPS), "-start_number", "0", "-i", str(Path(tmp)/"%06d.png"),
            "-i", str(audio), *filtering, "-map", "1:a:0", "-map_metadata", "-1",
            "-fps_mode", "passthrough", "-color_range", "tv",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", finish.TRANSFER,
            "-metadata", "title="+edit.TITLE, "-metadata", "artist="+edit.AUTHOR,
            "-metadata", "comment=Science Fair, private screening. "+MODEL_CREDIT,
            "-ac", "2", "-ar", str(edit.RATE),
        ]
        if master:
            cmd += ["-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", pixel,
                    "-c:a", "pcm_s24le", "-movflags", "+write_colr"]
        else:
            cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "15",
                    "-pix_fmt", pixel, "-g", str(edit.FPS*2), "-c:a", "aac", "-b:a", "256k",
                    "-movflags", "+faststart+write_colr"]
            if keyframes:
                cmd += ["-force_key_frames", ",".join(f"{i/edit.FPS:.6f}" for i in keyframes)]
        subprocess.run(cmd+[str(movie)], check=True)


def timing_error(mixed, decoded):
    """Compare four separate parts of the decoded render against its intended mix."""
    if len(decoded) < len(mixed) or len(decoded) - len(mixed) >= 1024:
        raise ValueError("Unexpected decoded duration or encoder padding")
    drifts = []
    for u in (.13, .39, .63, .85):
        middle = round(u*len(mixed))
        target = mixed[middle-4096:middle+4096].mean(axis=1)
        actual = decoded[middle-4096-2200:middle+4096+2200].mean(axis=1)
        if np.max(abs(target)) < .0005:
            continue
        shift = int(np.argmax(np.correlate(actual, target, mode="valid"))) - 2200
        section = actual[2200+shift:2200+shift+len(target)]
        correlation = float(np.corrcoef(section, target)[0, 1])
        if abs(shift) > 24 or not .97 < correlation <= 1.00001:
            raise ValueError(f"Check mix sync at sample {middle}, offset {shift}")
        drifts.append(dict(sample=middle, delta=shift, correlation=round(correlation, 6)))
    if len(drifts) < 2:
        raise ValueError("Insufficient audible samples for a sync check")
    return drifts


def audit(movie, mixed, count, spec, first, first_png):
    """Decode every output frame. Quantify anomalies for a subsequent visual pass."""
    meta = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", str(movie)
    ]))
    video, audio = meta["streams"]
    comment = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format_tags=comment",
        "-of", "default=nw=1:nk=1", str(movie)
    ]).decode("utf-8")
    if MODEL_CREDIT not in comment:
        raise ValueError("Check the robin model credit in the media metadata")
    master = movie.suffix == ".mov"
    expected = ("prores", "yuv422p10le", "pcm_s24le") if master else ("h264", "yuv420p", "aac")
    if (video["codec_name"], video["pix_fmt"], audio["codec_name"]) != expected:
        raise ValueError("Check movie streams and bit depth")
    signal = finish.colour(video)
    if (video["width"], video["height"]) != spec[:2] or int(video["nb_frames"]) != count:
        raise ValueError("Check encoded gate and frame count")
    measured = finish.studio_range(movie, first_png) if master else None
    if (Fraction(video["avg_frame_rate"]) != edit.FPS or audio["channels"] != 2
            or int(audio["sample_rate"]) != edit.RATE
            or abs(float(video["duration"])-count/edit.FPS) > .0001
            or abs(float(audio["duration"])-count/edit.FPS) > .022):
        raise ValueError("Check encoded clock or sound format")
    drifts = timing_error(mixed, mix.decode(movie))
    pixels = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(movie),
        "-map", "0:v:0", "-an", "-vf", "scale=160:67:flags=area,format=gray",
        "-fps_mode", "passthrough", "-f", "rawvideo", "-"
    ])
    luma = np.frombuffer(pixels, dtype=np.uint8).reshape(count, -1)
    if luma.shape[1] != 160*67:
        raise ValueError("Decoded video length differs from the edit")
    light = luma.mean(axis=1)
    delta = abs(np.diff(luma.astype(np.int16), axis=0)).mean(axis=1)
    changes = np.argsort(delta)[-36:][::-1]
    return dict(pictures=count, start=first, fps=edit.FPS,
                width=video["width"], height=video["height"], codec=expected,
                transfer=video.get("color_transfer"), matrix=video.get("color_space"), signal=signal,
                prores_range=measured,
                audio_checks=drifts, luma_range=[round(float(v), 2) for v in (min(light), max(light))],
                near_black=(np.flatnonzero(light < 4)+first).tolist(),
                indistinguishable=(np.flatnonzero(delta < .005)+first+1).tolist(),
                largest_changes=[dict(frame=first+int(i)+1, difference=round(float(delta[i]), 2))
                                 for i in changes])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for parameter in ("map", "music", "shots", "frames", "out"):
        parser.add_argument("--"+parameter, required=True, type=Path)
    parser.add_argument("--ids", nargs="+", choices=list(edit.BOARD), default=list(edit.BOARD))
    parser.add_argument("--foley", type=float, default=1., help="Effects gain from 0 to 2")
    parser.add_argument("--impact-db", type=float, default=0.,
                        help="Trim the two foot contacts and rail only, -12 to +12 dB")
    parser.add_argument("--master", action="store_true", help="Export full-resolution ProRes HQ")
    parser.add_argument("--grain", type=float, default=finish.GRAIN,
                        help="Luma grain opacity from 0 to .25 for native production images")
    args = parser.parse_args()
    dest = args.out.resolve()
    if (os.name != "nt" or dest.is_relative_to(HERE.parent) or dest.exists()
            or args.frames.resolve().is_relative_to(HERE.parent)):
        parser.error("Choose a fresh private destination and the Windows frame sequence")
    timeline = edit.read(args.map)
    scenes = [edit.scene(timeline, name) for name in args.ids]
    first = scenes[0].start
    files, spec, receipts = pictures(args.frames, args.shots, scenes)
    if args.master and (spec[:3] != (*edit.SIZE, 16) or spec[3] != "master"):
        parser.error("The master requires the 16-bit native production sequence")
    if spec[3] not in ("proof", "animatic", "master"):
        parser.error("Choose a complete proof, animatic or master")
    if spec[3] == "master" and spec[:3] != (*edit.SIZE, 16):
        parser.error("Choose native 3840 × 1608 RGB16 pictures for delivery")
    grain = args.grain if spec[3] == "master" else None
    if not 0 <= args.grain <= .25:
        parser.error("Select a grain opacity from 0 to .25")
    cuts = [i-first for item in scenes for i in (item.start, *(item.start+j for j in item.cuts))
            if first < i]
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Keep incomplete output away from the destination. On Windows rename
    # refuses a pre-existing directory, protecting earlier screening versions.
    with tempfile.TemporaryDirectory(prefix="screen-", dir=dest.parent) as tmp:
        folder = Path(tmp)/"Reel"
        folder.mkdir()
        sound, mixed = mix.stems(args.music, timeline, scenes, folder, args.foley,
                                 impact_db=args.impact_db)
        name = "The Hidden Hours" if len(files) == timeline["frames"] else "Approach"
        movie = folder/(name+(".mov" if args.master else ".mp4"))
        print("Encoding", len(files), "pictures", spec, "samples", sound["sample_count"],
              flush=True)
        encode(files, folder/mix.COMBINED, movie, args.master, cuts, grain)
        report = audit(movie, mixed, len(files), spec, first, files[0])
        report.update(sound=sound, recipes=receipts, map_hash=digest(args.map),
                      export=digest(HERE/"assemble.py"), mixer=digest(HERE/"mix.py"),
                      finish=digest(HERE/"finish.py"), grain=grain,
                      movie=movie.name, ids=args.ids)
        (folder/"audit.json").write_text(json.dumps(report, indent=2, allow_nan=False),
                                         encoding="utf-8")
        folder.rename(dest)
    print("Decoded frames", report["pictures"], "luma", report["luma_range"],
          "near-black pictures", len(report["near_black"]),
          "adjacent repeats", len(report["indistinguishable"]),
          "maximum sample error", max(abs(m["delta"]) for m in report["audio_checks"]))
    print("Saved", movie.name, flush=True)


if __name__ == "__main__":
    main()
