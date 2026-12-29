"""Private Windows check of the graded image, moving grain and two delivery codecs."""
import argparse
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

import numpy as np

import edit


HERE = Path(__file__).resolve().parent
GRAIN = .096
WORKING = "yuv422p10le"
# Both the approved AgX PNGs and V8 review use the sRGB transfer. Converting
# display RGB to studio-range YUV changes the matrix and range only.
TRANSFER = "iec61966-2-1"
SIGNAL = ("setparams=range=tv:color_primaries=bt709:colorspace=bt709:"
          "color_trc=" + TRANSFER)
PLATE = ("scale=in_range=full:out_range=tv:out_color_matrix=bt709:"
         "flags=accurate_rnd+full_chroma_int")


def colour(video):
    values = (video.get("color_range", "unknown"), video.get("color_primaries"),
              video.get("color_transfer"), video.get("color_space"))
    # QuickTime nclc has no range bit. Require pixel evidence separately.
    implicit = (video.get("codec_name") == "prores" and video.get("pix_fmt") == WORKING
                and video.get("profile") == "HQ" and values[0] == "unknown")
    if (values[0] != "tv" and not implicit) or values[1:] != ("bt709", TRANSFER, "bt709"):
        raise ValueError(f"Check range, primaries, transfer and matrix: {values}")
    return values


def studio_range(movie, source):
    """Compare native RGB and decoded ProRes codes without normalizing the Y plane."""
    def first(path, pixel):
        raw = subprocess.check_output([
            "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "file,pipe",
            "-i", str(path), "-map", "0:v:0", "-an", "-frames:v", "1",
            "-pix_fmt", pixel, "-f", "rawvideo", "pipe:1"
        ])
        return np.frombuffer(raw, dtype="<u2")

    size = edit.SIZE[0] * edit.SIZE[1]
    # An odd stride co-prime to the width visits both column phases.
    rgb = first(source, "rgb48le").reshape(size, 3)[::37].astype(np.float32) / 65535.
    data = first(movie, WORKING)
    if data.size != 2 * size:
        raise ValueError("Check the native ProRes gate")
    observed = data[:size:37].astype(np.float32)
    y = .2126 * rgb[:, 0] + .7152 * rgb[:, 1] + .0722 * rgb[:, 2]
    limited, full = 64. + 876.*y, 1023.*y
    # The predictions nearly coincide around middle grey. Inspect pixels
    # where they differ by at least 24 codes, leaving room for HQ and grain.
    useful = np.abs(limited - full) >= 24
    count = int(useful.sum())
    if count < 1000:
        raise ValueError("Too few light or dark pixels to distinguish the two ranges")
    studio_error = float(np.mean(np.abs(observed - limited)[useful]))
    full_error = float(np.mean(np.abs(observed - full)[useful]))
    report = dict(picture=0, samples=count, studio_mae=round(studio_error, 4),
                  full_mae=round(full_error, 4))
    print("ProRes range, 10-bit luma", json.dumps(report), flush=True)
    if not studio_error < min(12., .40 * full_error):
        raise ValueError("Check ProRes studio range against the first original RGB image")
    return report


def graph(count, amount, pixel, *, crop=False):
    """Keep the original 10-bit chroma and add a small achromatic grain layer."""
    if not 0 <= amount <= .25 or pixel not in (WORKING, "yuv420p") or count < 1:
        raise ValueError("Check the output format, grain strength and frame count")
    image = f"[0:v:0]{PLATE},format={WORKING},setsar=1"
    if amount:
        # 130 sRGB grey becomes approximately code 128 in studio range.
        # Only the grain source passes through 8-bit noise. The film stays
        # 10-bit until the final MP4 conversion, after the luma blend.
        image += (f"[photo];color=c=0x828282:s=2560x1072:r={edit.FPS},"
                  f"trim=end_frame={count},format=yuv420p,"
                  "noise=c0_seed=4297:c0s=37:c0f=t+u,"
                  "scale=3840:1608:in_range=tv:out_range=tv:flags=bilinear,"
                  f"format={WORKING},setsar=1[grain];[photo][grain]"
                  f"blend=c0_mode=grainmerge:c0_opacity={amount:.6f}:"
                  "c1_mode=normal:c2_mode=normal:c1_opacity=1:c2_opacity=1:shortest=1")
    if pixel != WORKING:
        image += ",scale=in_range=tv:out_range=tv:flags=accurate_rnd+full_chroma_int"
    if crop:
        image += ",crop=448:256"
    return image + f",format={pixel},{SIGNAL}[graded]"


def _sample(source, amount, n):
    pixels = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-loop", "1",
        "-framerate", str(edit.FPS), "-i", str(source), "-filter_complex",
        graph(n, amount, WORKING, crop=True), "-map", "[graded]", "-frames:v", str(n),
        "-pix_fmt", WORKING, "-f", "rawvideo", "-"
    ])
    return np.frombuffer(pixels, dtype="<u2").reshape(n, 2, 448*256).astype(np.int16)


def _texture(source, amount):
    baseline = _sample(source, 0., 1)
    sample = _sample(source, amount, 8)
    difference = sample - baseline
    dy = difference[:, 0].astype(np.float32)/4.
    shift = float(np.mean(dy))
    spread = float(np.std(dy))
    motion = float(np.std(np.diff(dy, axis=0)))
    chroma = int(np.max(np.abs(difference[:, 1])))
    print("Grain signal", json.dumps(dict(
        bias=round(shift, 4), deviation=round(spread, 4),
        temporal_change=round(motion, 4), chroma_change=chroma,
    )), flush=True)
    if (chroma or abs(shift) > .45 or not .15 < spread < 1.9
            or not .85*spread < motion < 1.75*spread):
        raise ValueError("Check luminance, temporal grain and chroma before mastering")


def _delivery(source, amount):
    import assemble
    import mix

    n = 32
    # A quiet, nonmusical filtered-noise probe for the four clock checks.
    rng = np.random.default_rng(413)
    length = edit.SAMPLES*n
    kernel = np.hanning(21)
    noise = rng.normal(0., .064, (length+20, 2))
    signal = np.column_stack([np.convolve(channel, kernel/kernel.sum(), mode="valid")
                              for channel in noise.T]).astype(np.float32)
    with tempfile.TemporaryDirectory(prefix="codec-check-", dir=source.parent) as tmp:
        sound = Path(tmp)/"Clock.wav"
        mix.save(sound, signal)
        for master in (False, True):
            movie = Path(tmp)/("Check.mov" if master else "Check.mp4")
            assemble.encode([source]*n, sound, movie, master, [], amount)
            info = assemble.audit(movie, signal, n, edit.SIZE, 0, source)
            print("Decoded delivery probe", info["codec"], info["pictures"],
                  "pictures, sample offsets", [r["delta"] for r in info["audio_checks"]],
                  "range, primaries, transfer, matrix", info["signal"],
                  "bytes", movie.stat().st_size, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--still", type=Path, required=True)
    parser.add_argument("--grain", type=float, default=GRAIN)
    args = parser.parse_args()
    source = args.still.resolve()
    if os.name != "nt" or not source.is_file() or source.is_relative_to(HERE.parent):
        parser.error("Choose a private native image on the Windows PC")
    with source.open("rb") as file:
        header = file.read(26)
    if (header[:8] != b"\x89PNG\r\n\x1a\n" or
            header[16:] != struct.pack(">IIBB", *edit.SIZE, 16, 2)):
        parser.error("Provide a native RGB16 3840 × 1608 PNG")
    if args.grain:
        _texture(source, args.grain)
    _delivery(source, args.grain)


if __name__ == "__main__":
    main()
