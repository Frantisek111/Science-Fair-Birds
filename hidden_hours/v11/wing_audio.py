"""Private V11 foley timing study. Reuse the owner's verified PCM streams on Windows."""
import argparse
from hashlib import sha256
import json
from math import floor, tau
import os
from pathlib import Path
import shutil
import sys

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import edit
import mix
from v11 import motion, wing
from v11.contract import CONTACT, LAUNCH, Study


CLOCK = "069eaec998af055800aa009fdccdf756a9bd85e87686df45e08ac009b47fa3d3"
# Actual common gain of the verified +6 dB comparison. Check against PCM before use.
PREVIEW_GAIN = .85616364
QUANTUM = 2.**-23


def digest(path):
    result = sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024*1024), b""):
            result.update(chunk)
    return result.hexdigest()


def _sweeps(actor, start, stop):
    """Measure the steepest drop of the two outer hand joints of each power stroke."""
    def high(frame):
        pose = actor(frame)
        values = []
        for side, hinge in zip((-1, 1), motion.SHOULDERS):
            joints = wing.joints(pose, side, hinge)
            values.append(joints.knuckle.z-joints.shoulder.z)
        return sum(values)*.5

    def speed(frame):
        return (high(frame-.01)-high(frame+.01))/.02

    def crossing(turn):
        lo, hi = start, stop
        for _ in range(27):
            mid = (lo+hi)*.5
            if actor(mid).phase < turn*tau:
                lo = mid
            else:
                hi = mid
        return (lo+hi)*.5

    first = round(actor(start).phase/tau)
    last = floor(actor(stop).phase/tau-.64)
    rows = []
    for n in range(first, last+1):
        a, b = crossing(n+.02), crossing(n+.64)
        # Work in fractional edit pictures to retain the change of speed.
        step = (b-a)/20.
        pick = max(range(21), key=lambda i: speed(a+i*step))
        lo, hi = max(a, a+(pick-1)*step), min(b, a+(pick+1)*step)
        for _ in range(17):
            left, right = (2.*lo+hi)/3., (lo+2.*hi)/3.
            if speed(left) < speed(right):
                lo = left
            else:
                hi = right
        f = (lo+hi)*.5
        amplitude = max(.26, min(1., actor(f).spread))
        if not (start < f < stop and speed(f) > 0.):
            raise ValueError(f"Check the wing sweep for cycle {n}")
        rows.append(dict(frame=f, amplitude=amplitude, mm_per_picture=speed(f),
                         sample=round(f*mix.FRAME)))
    return rows


def movements(ctx):
    actor = motion.Performance(ctx)
    rows = {"04": _sweeps(actor, LAUNCH, CONTACT),
            "12": _sweeps(actor, actor.depart, actor.depart+58)}
    if (len(rows["04"]) != 7 or not rows["12"]
            or rows["04"][-1]["frame"] <= edit.scene(ctx.timeline, "05").start):
        raise ValueError("Check downstrokes across the cut and on departure")
    timing = {}
    for sid, events in rows.items():
        chapter = edit.scene(ctx.timeline, sid)
        timing[sid] = [(row["frame"]-chapter.start, row["amplitude"]) for row in events]
    return rows, timing


def _delta(scenes, timing, samples):
    # Only the old and new original sound effects are computed here. Each
    # chapter has its own random stream, including the two separate footfalls.
    old, old_cues = mix.prepare_effects(scenes)
    new, new_cues = mix.prepare_effects(scenes, wing_sweeps=timing)
    mask = np.zeros(samples, dtype=bool)
    for cue in [*old_cues, *new_cues]:
        if cue["cue"] == "Wing":
            i = cue["local_sample"]
            mask[i:i+cue["count"]] = True
    new -= old
    if np.any(new[~mask]) or not np.any(new[mask]):
        raise ValueError("Expected changes to wing sound only")
    if np.any(mask[CONTACT*mix.FRAME:CONTACT*mix.FRAME+11920]):
        raise ValueError("Check separation from the stronger landing")
    return old, new*PREVIEW_GAIN, mask, [c for c in new_cues if c["cue"] == "Wing"]


def _peak(signal):
    return float(np.max(np.abs(signal)))


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", required=True, type=Path)
    parser.add_argument("--name", required=True, help="New simple name under Film/V11/Audio")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if os.name != "nt" or not bpy.app.background or bpy.data.filepath:
        parser.error("Use a fresh Windows Blender instance")
    home = args.home.resolve(strict=True)
    root = (home/"Film"/"V11").resolve(strict=True)
    audio = (root/"Audio").resolve(strict=True)
    src = (audio/"Impact06"/"Plus06").resolve(strict=True)
    dest = audio/args.name
    if (not args.name.isascii() or not args.name.isalnum() or dest.exists()
            or not root.is_relative_to(home) or not audio.is_relative_to(root)
            or not src.is_relative_to(audio) or dest.resolve().parent != audio):
        parser.error("Choose an unused private V11 Audio destination")
    mapping = (home/"Private"/"MapV2"/"edit.json").resolve(strict=True)
    if not mapping.is_relative_to(home) or digest(mapping) != CLOCK:
        raise ValueError("Use the preserved edit clock")
    timeline = edit.read(mapping)
    ctx = Study(None, root/"Library", "flight", 574, LAUNCH, CONTACT, timeline)
    rows, timing = movements(ctx)
    scenes = [edit.scene(timeline, item["id"]) for item in timeline["scenes"]]
    n = timeline["frames"]*mix.FRAME
    names = (mix.SCORE, mix.EFFECTS, mix.COMBINED)
    if any((src/name).resolve(strict=True).parent != src for name in names):
        raise ValueError("Check the verified local stems")
    originals = [digest(src/name) for name in names]
    old, change, windows, cues = _delta(scenes, timing, n)
    targets = [e["sample"] for events in rows.values() for e in events]
    if len(cues) != len(targets):
        raise ValueError("A sweep is missing")
    errors = [abs(cue["apex_sample"]-target) for cue, target in zip(cues, targets)]
    if max(errors) > 1:
        raise ValueError("A wing transient is off the motion clock")
    song, sound, total = [mix.decode(src/name) for name in names]
    if any(len(s) != n for s in (song, sound, total)) or _peak(total-sound-song) > 3*QUANTUM:
        raise ValueError("Mismatched stereo source stems")
    error = _peak(sound[windows]-PREVIEW_GAIN*old[windows])
    if error > 3*QUANTUM:
        raise ValueError("The reference foley does not match these wing windows")
    del old
    fx, combined = sound+change, total+change
    if max(_peak(fx), _peak(combined)) > mix.CEILING+1.e-6:
        raise ValueError("The new sweeps need more headroom. Keep the track unchanged")
    dest.mkdir()
    shutil.copyfile(src/mix.SCORE, dest/mix.SCORE)
    for name, output, reference in ((mix.EFFECTS, fx, sound), (mix.COMBINED, combined, total)):
        mix.save(dest/name, output)
        checked = mix.decode(dest/name)
        if (len(checked) != n or not np.array_equal(checked[~windows], reference[~windows])
                or _peak(output-checked) > 1.1*QUANTUM):
            raise ValueError("The PCM changed outside a wing cue or failed to round trip")
    if originals != [digest(src/name) for name in names] or digest(dest/mix.SCORE) != originals[0]:
        raise ValueError("The original media changed")
    result = dict(clock=CLOCK, samples=n, original=originals,
                  output=[digest(dest/name) for name in names],
                  strokes=rows, air=cues, max_peak_error_samples=max(errors),
                  max_original_air_error=error, changed_envelope_samples=int(windows.sum()),
                  first_contact=CONTACT*mix.FRAME, mix_peak=_peak(combined))
    with (dest/"timing.json").open("x", encoding="utf-8") as file:
        json.dump(result, file, indent=2)
    print("Verified", len(rows["04"]), "approach strokes and", len(rows["12"]),
          "departure strokes. Maximum peak timing error", max(errors), "samples.", flush=True)


if __name__ == "__main__":
    run()
