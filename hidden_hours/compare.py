"""Compare every picture and the sound of the three private Windows exports."""
import argparse
from fractions import Fraction
import json
import os
from pathlib import Path
import subprocess

import numpy as np

from assemble import digest
from continuity import private
import edit
import finish
import mix
import watch


COUNT = 120 * edit.FPS
SMALL = (3, 134, 320)  # 8-bit studio-range Y, Cb, Cr for direct comparison.
ROLES = ("viewing", "preview", "master")
STEMS = (mix.SCORE, mix.EFFECTS, mix.COMBINED)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def child(folder, name):
    item = private(folder / name)
    require(item.parent == folder and item.is_file(), f"Missing local {name}")
    return item


def probe(movie, gate, master):
    """Sort presentation times first because the H.264 files can use B-frames."""
    fields = ("stream=codec_name,profile,pix_fmt,width,height,avg_frame_rate,time_base,"
              "duration_ts,nb_frames,sample_aspect_ratio,color_range,color_primaries,"
              "color_transfer,color_space:packet=pts,duration")
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-f", "mov",
        "-select_streams", "v:0", "-show_entries", fields, "-of", "json", str(movie)
    ]))
    video, = data["streams"]
    codec = ("prores", "yuv422p10le") if master else ("h264", "yuv420p")
    require((video["codec_name"], video["pix_fmt"]) == codec
            and (not master or video["profile"] == "HQ")
            and video["sample_aspect_ratio"] == "1:1"
            and (video["width"], video["height"]) == gate,
            "Check the selected movie's profile and gate")
    signal = finish.colour(video)
    ticks = Fraction(video["time_base"]) * edit.FPS
    pts = sorted(int(p["pts"]) for p in data["packets"])
    require(Fraction(video["avg_frame_rate"]) == edit.FPS
            and int(video["duration_ts"])*ticks == COUNT
            and int(video["nb_frames"]) == len(pts) == COUNT
            and all(int(p["duration"])*ticks == 1 for p in data["packets"])
            and all(i == timestamp*ticks for i, timestamp in enumerate(pts)),
            "Check frame times and durations")
    return signal


def audio_clock(movie, master):
    """Check the container timeline before any conversion to stereo samples."""
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-f", "mov",
        "-select_streams", "a:0", "-show_entries",
        "stream=codec_name,channels,sample_rate,time_base,start_pts,duration_ts:"
        "packet=pts,duration:packet_side_data=skip_samples,discard_padding",
        "-of", "json", str(movie)
    ]))
    audio, = data["streams"]
    ticks = Fraction(audio["time_base"]) * edit.RATE
    expected = COUNT * edit.SAMPLES
    limit = 0 if master else 1023
    require(audio["codec_name"] == ("pcm_s24le" if master else "aac")
            and audio["channels"] == 2 and int(audio["sample_rate"]) == edit.RATE
            and int(audio["start_pts"]) == 0
            and 0 <= int(audio["duration_ts"])*ticks - expected <= limit,
            "Check native sound format, start or duration")
    packets = data["packets"]
    cursor = priming = tail = 0
    for i, packet in enumerate(packets):
        begin = int(packet["pts"]) * ticks
        end = begin + int(packet["duration"]) * ticks
        for info in packet.get("side_data_list", ()):
            skip = int(info.get("skip_samples", 0))
            pad = int(info.get("discard_padding", 0))
            require((not skip or i == 0) and (not pad or i == len(packets)-1),
                    f"Unexpected interior audio edit at packet {i}")
            priming += skip
            tail += pad
            begin += skip
            end -= pad
        require(begin == cursor and end >= begin and end.denominator == 1,
                f"Check sound packet {i} at sample {cursor}")
        cursor = end
    require(0 <= cursor - expected <= limit and (not master or not (priming or tail)),
            "Check final audio packet against the picture clock")
    return dict(packets=len(packets), priming=priming, tail=tail, end=int(cursor))


def soundcheck(movies, folders):
    """Compare the reference mix to the actual samples from every container."""
    for name in STEMS:
        require(len({digest(child(f, name)) for f in folders.values()}) == 1,
                "The three reels have different WAV sources")
    pcm = mix.decode(child(folders["master"], mix.COMBINED))
    require(pcm.shape == (COUNT * edit.SAMPLES, 2)
            and np.array_equal(pcm, mix.decode(movies["master"])),
            "ProRes PCM differs from the intended stereo mix")
    # Look at each channel separately. One side could drop out while the
    # other continues. Each 125 ms interval is exactly three pictures.
    def levels(samples):
        windows = samples.reshape(-1, 3 * edit.SAMPLES, 2)
        return np.sqrt(np.mean(windows ** 2, axis=1, dtype=np.float64))

    reference = levels(pcm)
    result = {}
    for role in ("preview", "viewing"):
        signal = mix.decode(movies[role])
        padding = len(signal) - len(pcm)
        require(0 <= padding < 1024, f"Unexpected AAC duration in {role}")
        audio = signal[:len(pcm)]
        measured = levels(audio)
        gaps = np.argwhere((reference > .001) & (measured < reference * .01))
        if gaps.size:
            i, channel = map(int, gaps[0])
            raise ValueError(f"Check {role} channel {channel+1} at global picture {3*i}")
        residual = levels(audio - pcm)
        result[role] = dict(padding=padding, peak=float(np.max(np.abs(audio))),
                            windows=len(measured), worst_rms=residual.max(axis=0).tolist(),
                            first_picture=(residual.argmax(axis=0)*3).tolist())
    return result


def check(path, folders):
    clock = edit.read(path)
    require(clock.get("version") == "MapV2" and clock["frames"] == COUNT
            and clock["start_sample"] == 800, "Select the complete two-minute edit")
    receipts, movies, clocks = {}, {}, {}
    for role, folder in folders.items():
        print("Checking", role, flush=True)
        report = json.loads(child(folder, "audit.json").read_text(encoding="utf-8-sig"))
        preview = role == "preview"
        master = role == "master"
        title = "The Hidden Hours" + (".mov" if master else ".mp4")
        gate = (1280, 536) if preview else edit.SIZE
        require(report["movie"] == title and report["map_hash"] == digest(path)
                and report["ids"] == list(edit.BOARD) and report["start"] == 0
                and report["pictures"] == COUNT and report["sound"]["first_sample"] == 800
                and (report["width"], report["height"]) == gate,
                f"Wrong {role} assembly")
        _, cuts = watch.programme(clock, report)
        require(len(cuts) == 25, "Expected 26 takes in this edit")
        for sid in edit.BOARD:
            row, shot = report["recipes"][sid], edit.scene(clock, sid)
            stage = "animatic" if preview else "master"
            require((row["shot"], row["first"], row["frames"], row["stage"],
                     row["width"], row["height"], row["depth"]) ==
                    (sid, shot.start, shot.n, stage, *gate, 8 if preview else 16),
                    f"Wrong {role} camera receipt at {sid}")
            if role != "viewing":
                ref = receipts["viewing"]["recipes"][sid]
                require(all(row[k] == ref[k] for k in ("source", "clock", "recipe")),
                        f"Different {role} camera at {sid}")
        receipts[role] = report
        movies[role] = child(folder, title)
        clocks[role] = dict(signal=probe(movies[role], gate, master),
                            audio=audio_clock(movies[role], master))
    view, master = receipts["viewing"], receipts["master"]
    require(all(view[k] == master[k] for k in ("recipes", "grain", "finish", "mixer", "export")),
            "Check the native picture sources and finishing settings")
    sample = master["prores_range"]
    require(sample["picture"] == 0 and sample["samples"] >= 1000
            and 0 <= sample["studio_mae"] < min(12., .40 * sample["full_mae"]),
            "Check the decoded studio range measurement in the ProRes audit")
    clocks["master"]["prores_range"] = sample
    return movies, clocks, [c["frame"] for c in cuts]


def decode(movie, consume):
    """One local decoder at a time. Never write the reduced images to disk."""
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "file,pipe",
           "-f", "mov", "-threads", "4", "-i", str(movie), "-map", "0:v:0", "-an",
           "-filter_threads", "1", "-vf",
           "scale=320:134:in_range=tv:out_range=tv:flags=area,format=yuv444p",
           "-fps_mode", "passthrough", "-threads:v", "1", "-f", "rawvideo", "pipe:1"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        try:
            size = int(np.prod(SMALL))
            for i in range(COUNT):
                block = proc.stdout.read(size)
                require(len(block) == size, f"Short picture at {i}")
                consume(i, np.frombuffer(block, dtype=np.uint8).reshape(SMALL))
            require(not proc.stdout.read(1), "Extra picture data")
        except BaseException:
            proc.kill()
            raise
        if proc.wait():
            raise subprocess.CalledProcessError(proc.returncode, cmd)


def compare(movie, ref, cuts):
    # Opposite sides of each intended cut provide a deliberate timing mismatch.
    opposite = {i: j for c in cuts for i, j in ((c-1, c), (c, c-1))}
    transitions = []
    rows = np.empty((COUNT, 7))
    y = np.arange(0, SMALL[1], 17)
    area = np.diff(np.append(y, SMALL[1]))[:, None] * 16

    def measure(i, frame):
        diff = frame.astype(np.int16) - ref[i]
        absolute = np.abs(diff)
        # Twenty columns and eight rows including the bottom fifteen lines.
        bands = np.add.reduceat(absolute[0], y, axis=0, dtype=np.int32)
        tiles = bands.reshape(len(y), -1, 16).sum(2) / area
        rows[i, :3] = absolute.mean(axis=(1, 2))
        rows[i, 3:6] = diff.mean(axis=(1, 2))
        rows[i, 6] = tiles.max()
        if i in opposite:
            other = np.abs(frame.astype(np.int16) - ref[opposite[i]]).mean()
            same = absolute.mean()
            transitions.append(dict(frame=i, same=round(float(same), 5),
                                    opposite=round(float(other), 5), review=bool(other <= same)))

    decode(movie, measure)
    require(len(transitions) == 2*len(cuts), "Missing a cut neighbour")
    names = ("Y", "Cb", "Cr", "Y_bias", "Cb_bias", "Cr_bias", "local_Y")
    metrics = {}
    for column, label in enumerate(names):
        scores = rows[:, column]
        order = np.argsort(-np.abs(scores), kind="stable")
        picks = []
        for i in order:
            if all(abs(int(i)-p["frame"]) > 3 for p in picks):
                picks.append(dict(frame=int(i), value=round(float(scores[i]), 5)))
                if len(picks) == 6:
                    break
        metrics[label] = dict(mean=round(float(scores.mean()), 5), largest=picks)
    return dict(pictures=COUNT, measures=metrics, transitions=transitions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("map", *ROLES, "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("Use the production Windows installation")
    dest = private(args.out)
    folders = {role: private(getattr(args, role)) for role in ROLES}
    require(len(set(folders.values())) == 3 and not dest.exists()
            and not any(dest.is_relative_to(f) for f in folders.values()),
            "Use three separate reels and a fresh private report path")
    movies, clocks, cuts = check(private(args.map), folders)
    results = {"clocks": clocks, "audio": soundcheck(movies, folders)}
    base = np.empty((COUNT, *SMALL), dtype=np.uint8)
    print("Reading the viewing copy", flush=True)
    decode(movies["viewing"], base.__setitem__)
    for role in ("preview", "master"):
        print("Comparing", role, flush=True)
        data = compare(movies[role], base, cuts)
        results[role] = data
        print("Pictures", data["pictures"], "largest Y changes", data["measures"]["Y"]["largest"],
              "check cuts at", [r["frame"] for r in data["transitions"] if r["review"]], flush=True)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("x", encoding="utf-8") as file:
        json.dump(results, file, allow_nan=False, indent=2)
    print("Verified 3 clocks, 3 matching WAV stems, 5760000 master stereo sample frames")


if __name__ == "__main__":
    main()
