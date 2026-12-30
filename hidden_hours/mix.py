"""Private stereo edit and a separate, original effects stem. No music synthesis."""
from math import exp, pi, sqrt
import subprocess

import numpy as np

import edit
import kinematics


RATE = edit.RATE
FRAME = edit.SAMPLES
SCORE = "Waterfalls.wav"
EFFECTS = "Foley.wav"
COMBINED = "Screening mix.wav"
CONTACT = ("Near pad", "Far pad", "Rail")
CEILING = 10**(-1.6/20)


def decode(path, start=0, stop=None):
    """Always decode from source zero, including any MP3 priming information."""
    selector = f"aresample={RATE},atrim=start_sample={start}"
    if stop is not None:
        selector += f":end_sample={stop}"
    block = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(path),
        "-map", "0:a:0", "-vn", "-af", selector, "-ac", "2", "-ar", str(RATE),
        "-f", "f32le", "-"
    ])
    samples = np.frombuffer(block, dtype="<f4").reshape(-1, 2).copy()
    if not np.isfinite(samples).all() or not samples.size:
        raise ValueError("Check decoded stereo samples")
    if stop is not None and len(samples) != stop-start:
        raise ValueError("The decoded track is shorter than the picture edit")
    return samples


def save(path, signal):
    if np.max(np.abs(signal)) > .9999:
        raise ValueError("Protect the master from clipping")
    subprocess.run([
        "ffmpeg", "-nostdin", "-v", "error", "-n", "-f", "f32le", "-ar", str(RATE),
        "-ac", "2", "-i", "-", "-map_metadata", "-1", "-c:a", "pcm_s24le", str(path)
    ], input=np.asarray(signal, dtype="<f4").tobytes(), check=True)


def rush(rng, duration, low, high, rise, decay):
    """A short filtered stream of air or granular friction with tapered ends."""
    count = round(duration*RATE)
    t = np.arange(count)/RATE
    spectrum = np.fft.rfft(rng.standard_normal(count))
    f = np.fft.rfftfreq(count, 1/RATE)
    spectrum *= (1-np.exp(-(f/low)**2))*np.exp(-(f/high)**2)
    wave = np.fft.irfft(spectrum, n=count)
    wave *= (1-np.exp(-t/rise))*np.exp(-t/decay)
    wave *= np.minimum(1, (duration-t)/.008)
    return np.asarray(wave/max(np.max(abs(wave)), 1.e-7), dtype=np.float32)


def knock(rng, stiffness):
    """Impulse of a tiny pad on hollow timber, or a switch on a metal deck."""
    base = rush(rng, .165, 490, 6400, .00018, .0045)
    t = np.arange(len(base))/RATE
    for hz, strength, tail in ((153, .47, .028), (371, .28, .021), (947, .16, .008)):
        base += (strength*np.sin(2*pi*hz*stiffness*t)*np.exp(-t/tail)
                 * (1-np.exp(-t/.00047)))
    return base


def prepare_effects(scenes, *, landing=None, wing_sweeps=None):
    first, end = scenes[0].start, scenes[-1].start+scenes[-1].n
    effects = np.zeros(((end-first)*FRAME, 2), dtype=np.float32)
    cues = []

    def place(label, frame, waveform, gain, pan=0., delay=0., apex=None):
        index = round((frame-first)*FRAME+delay*RATE)
        a = max(0, index)
        b = min(len(effects), index+len(waveform))
        if a >= b:
            return
        pan = max(-1, min(1, pan))
        stereo = np.array([sqrt(.5-.5*pan), sqrt(.5+.5*pan)], dtype=np.float32)
        sound = waveform[a-index:b-index, None] * (stereo*gain)
        effects[a:b] += sound
        if landing is not None and label in CONTACT:
            if label in landing or len(sound) != len(waveform):
                raise ValueError("Expected one complete pair of feet on the bamboo")
            landing[label] = (a, sound)
        cues.append(dict(cue=label, global_frame=round(frame, 3), local_sample=a, count=b-a))
        if apex is not None and a <= index+apex < b:
            cues[-1]["apex_sample"] = index+apex

    for ctx in scenes:
        rng = np.random.default_rng(95461 + ctx.start)
        start = ctx.start
        if ctx.id in edit.OUTDOOR:
            length = ctx.n/edit.FPS
            for j in range(2):
                breeze = rush(rng, length, 120, 690, .42, length*.73)
                breeze *= np.clip(np.arange(len(breeze))[::-1]/(RATE*.45), 0, 1)
                place("Garden air", start, breeze, .005, -.86 if j == 0 else .86)
        if ctx.id == "01":
            place("Rime", start+round(.18*(ctx.n-1)), rush(rng, .53, 2350, 10800, .006, .1),
                  .019, -.44)
        if ctx.id in ("04", "12"):
            release = ctx.event("launch" if ctx.id == "04" else "depart")
            place("Timber release", start+release, knock(rng, 1.65), .032, -.17)
            place("Snow slip", start+release, rush(rng, .41, 1950, 8500, .011, .075), .025)
            # The prototype follows its own FBX timing. The new bird supplies
            # its continuous measured wrist sweeps, including any across cuts.
            if wing_sweeps is None:
                from robin_time import downstrokes
                beats = ((i, 1.) for i in downstrokes(ctx))
            else:
                beats = wing_sweeps[ctx.id]
            previous = release
            for i, weight in beats:
                j = i-release
                if ctx.id == "12" and j > 58:
                    break
                if wing_sweeps is not None and (not i >= previous or not 0. < weight <= 1.):
                    raise ValueError("Check the measured wing sweep order and weight")
                stretch = min(2.5, max(.74, (i-previous)/7))
                previous = i
                gain = .032*exp(-j/28) if ctx.id == "12" else .038+.01*ctx.u(i)
                whoosh = rush(rng, .26*stretch, 225, rng.uniform(1650, 2800)/stretch,
                              .031*stretch, .052*stretch)
                apex = None if wing_sweeps is None else int(np.argmax(np.abs(whoosh)))
                advance = .062*stretch if apex is None else apex/RATE
                place("Wing", start+i, whoosh, gain*weight, -.18+.36*ctx.u(i), -advance, apex)
        if ctx.id == "05":
            hit = start+ctx.contact
            place("Near pad", hit, knock(rng, .84), .105, -.08)
            place("Far pad", hit+2, knock(rng, 1.3), .044, .24)
            place("Rail", hit, rush(rng, .24, 50, 165, .004, .031), .079)
            for j in range(12):
                offset = rng.uniform(.002, .32)
                place("Snow chip", hit, rush(rng, .06, 1880, 7690, .0006, .009),
                      .021*exp(-offset*4), rng.uniform(-.6, .55), offset)
            place("Claw grip", hit+4, rush(rng, .19, 800, 3900, .012, .04), .021, -.23)
        if ctx.id == "06":
            bite = start+ctx.event("bite")
            place("Beak", bite, knock(rng, 3.4), .032, .09)
            for j, offset in enumerate((0, .014, .062, .23, .36)):
                crack = rush(rng, .09, 1440, 6600, .0002, .006)
                place("Sunflower", bite+kinematics.CRACK, crack, .042/(j+1)**.78, .12, offset)
        if "notice" in ctx.events:
            frame = start+ctx.event("notice")
            for offset in (0, .135):
                motor = rush(rng, .12, 118, 276, .016, .066)
                motor *= .68+.32*np.cos(np.arange(len(motor))*2*pi*144/RATE)
                place("Desk vibration", frame, motor, .045, .18, offset)
            # The 10b marker only ends the alert animation on the desk.
            if ctx.id == "08":
                place("Glass tap", start+ctx.event("tap"), knock(rng, 2.95), .025, .09)
        if "key" in ctx.events:
            key = start+ctx.event("key")
            place("Enter", key, knock(rng, 2.2), .045, .17)
            place("Return spring", key, knock(rng, 3.6), .014, .14, .086)
    return effects, sorted(cues, key=lambda row: row["local_sample"])


def stems(music, timeline, scenes, folder, level=1., *, impact_db=0.):
    if not -12. <= impact_db <= 12. or (impact_db and not level):
        raise ValueError("Use a landing trim between -12 and +12 dB with audible effects")
    first, end = scenes[0].start, scenes[-1].start+scenes[-1].n
    a = timeline["start_sample"] + first*FRAME
    b = timeline["start_sample"] + end*FRAME
    track = decode(music, a, b)
    if not 0 <= level <= 2 or np.max(np.abs(track)) < .001:
        raise ValueError("Check the score and effects gain")
    landing = {}
    effects, cues = prepare_effects(scenes, landing=landing)
    effects *= level
    track *= 10**(-2.6/20)
    # MapV2 starts singing almost immediately and reaches the natural tail of
    # the source. Keep its short edge envelopes clear of both phrases. Retain
    # the old handles for MapV1 and for isolated excerpts.
    lead, release = timeline.get("edge_fade_samples", (round(.22*RATE), round(1.84*RATE)))
    head = lead if first == 0 else round(.055*RATE)
    tail = release if end == timeline["frames"] else round(.14*RATE)
    for n, reverse in ((head, False), (tail, True)):
        if type(n) is not int or not 1 <= n < len(track):
            raise ValueError("Check the edge fades against the selected excerpt")
        envelope = np.sin(np.linspace(0, pi/2, n, dtype=np.float32))**2
        for stem in (effects, track):
            part = stem[::-1] if reverse else stem
            part[:n] *= envelope[:, None]
    peak = max(float(np.max(abs(signal))) for signal in (track, track+effects, effects))
    gain = min(1., CEILING/peak)
    track *= gain
    effects *= gain
    # Keep the original gain even when the owner changes the contact. Add only
    # the difference from the three panned waveforms, never the overlapping air,
    # falling snow or claw movement. This preserves the score sample for sample.
    span = None
    if impact_db:
        if set(landing) != set(CONTACT):
            raise ValueError("Include camera 05 to adjust the landing")
        hit = landing["Near pad"][0]
        stop = max(i+len(sound) for i, sound in landing.values())
        if (landing["Rail"][0] != hit or landing["Far pad"][0] != hit+2*FRAME
                or hit < head or stop > len(track)-tail):
            raise ValueError("Check both grips and their distance from the edge fades")
        span = [hit, stop]
        change = (10**(impact_db/20)-1.) * level * gain
        for i, sound in landing.values():
            effects[i:i+len(sound)] += change*sound
    mixed = track+effects
    if span:
        window = slice(*span)
        if max(float(np.max(np.abs(s[window]))) for s in (effects, mixed)) > CEILING+1e-6:
            raise ValueError("Lower the landing trim to keep the original mix headroom")
    for name, signal in ((SCORE, track), (EFFECTS, effects), (COMBINED, mixed)):
        save(folder/name, signal)
    return dict(first_sample=a, last_sample_exclusive=b, sample_count=b-a, cues=cues,
                mix_peak=float(np.max(abs(mixed))), gain=gain, foley_gain=level,
                impact_db=impact_db, impact_samples=span,
                foley_peak=float(np.max(abs(effects)))), mixed
