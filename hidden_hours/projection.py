"""Make a smaller private projection MP4 from the two verified native deliveries."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

import assemble
import compare
from compare import child, require
from continuity import private
import edit
import finish
from handoff import fresh
import mix


SIZE = (1920, 804)
NAME = "The Hidden Hours - 1920.mp4"


def encode(master, viewing, cuts, movie):
    # Halve both axes. Preserve the graded transfer and existing grain.
    scale = ("scale=1920:804:flags=lanczos+accurate_rnd:in_range=tv:out_range=tv:"
             "in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p,setsar=1,")
    keys = ",".join(f"{frame/edit.FPS:.6f}" for frame in cuts)
    subprocess.run([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n",
        "-protocol_whitelist", "file", "-f", "mov", "-i", str(master),
        "-protocol_whitelist", "file", "-f", "mov", "-i", str(viewing),
        "-map", "0:v:0", "-map", "1:a:0", "-map_metadata", "1",
        "-vf", scale+finish.SIGNAL, "-fps_mode", "passthrough",
        "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.0",
        "-preset", "medium", "-crf", "16", "-maxrate", "16M", "-bufsize", "24M",
        "-g", str(edit.FPS*2), "-force_key_frames", keys, "-pix_fmt", "yuv420p",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709",
        "-color_trc", finish.TRANSFER, "-c:a", "copy", "-movflags", "+faststart+write_colr",
        str(movie),
    ], check=True)


def aac_packets(movie):
    """Hash each compressed payload with its exact sample time and duration."""
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-f", "mov",
        "-select_streams", "a:0", "-show_packets", "-show_entries",
        "stream=time_base:packet=pts,duration,data_hash",
        "-show_data_hash", "sha256", "-of", "json", str(movie)
    ]))
    stream, = data["streams"]
    samples = Fraction(stream["time_base"])*edit.RATE
    digest = sha256()
    require(data["packets"], "No audio packets")
    for packet in data["packets"]:
        algorithm, value = packet["data_hash"].split(":")
        require(algorithm.lower() == "sha256" and len(value) == 64, "Check AAC packet digest")
        start, length = (int(packet[k])*samples for k in ("pts", "duration"))
        require(start.denominator == length.denominator == 1 and length > 0,
                "Check AAC sample times and durations")
        # The AAC priming packet can begin before sample zero.
        digest.update(struct.pack(">qq", int(start), int(length)))
        digest.update(bytes.fromhex(value))
    return digest.hexdigest()


def verify(movie, folders, movies, clocks, cuts):
    viewing = movies["viewing"]
    compare.probe(movie, SIZE, False)
    audio = compare.audio_clock(movie, False)
    require(audio == clocks["viewing"]["audio"], "Check AAC packet timing")
    payload = aac_packets(movie)
    require(payload == aac_packets(viewing), "AAC payloads or packet times changed")
    require(np.array_equal(mix.decode(viewing), mix.decode(movie)), "Decoded stereo changed")
    reference = mix.decode(child(folders["viewing"], mix.COMBINED))
    report = assemble.audit(movie, reference, compare.COUNT, SIZE, 0, None)
    require(len(report["audio_checks"]) == 4, "Expected four waveform checks")
    base = np.empty((compare.COUNT, *compare.SMALL), dtype=np.uint8)
    compare.decode(movies["master"], base.__setitem__)
    match = compare.compare(movie, base, cuts)
    # Keep the presentation audit distinct from a native camera receipt.
    report.update(movie=movie.name, sha256=assemble.digest(movie), audio_clock=audio,
                  aac_packet_digest=payload, against_master=match,
                  source_movies={k: assemble.digest(v) for k, v in movies.items()},
                  source_audits={k: assemble.digest(child(v, "audit.json"))
                                 for k, v in folders.items()})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("map", "viewing", "master", "out"):
        parser.add_argument("--"+field, type=Path, required=True)
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("Use the production Windows workstation")
    # Check the literal path, including a dangling reparse point, before resolve().
    fresh(args.out)
    dest = private(args.out)
    folders = {key: private(getattr(args, key)) for key in ("viewing", "master")}
    require(len(set(folders.values())) == 2 and not dest.exists()
            and not any(dest.is_relative_to(folder) for folder in folders.values()),
            "Keep both native deliveries and choose a new projection folder")
    movies, clocks, cuts = compare.check(private(args.map), folders)
    with TemporaryDirectory(prefix="projection-", dir=dest.parent) as tmp:
        staged = Path(tmp)/"Reel"
        staged.mkdir()
        movie = staged/NAME
        encode(movies["master"], movies["viewing"], cuts, movie)
        report = verify(movie, folders, movies, clocks, cuts)
        with (staged/"projection.json").open("x", encoding="utf-8") as file:
            json.dump(report, file, indent=2, allow_nan=False)
        fresh(args.out)
        staged.rename(dest)
    match = report["against_master"]
    print("Saved", dest/NAME, "pictures", report["pictures"], "sha256", report["sha256"])
    print("Largest Y differences", match["measures"]["Y"]["largest"])
    print("Inspect cut neighbours", [p["frame"] for p in match["transitions"] if p["review"]])


if __name__ == "__main__":
    main()
