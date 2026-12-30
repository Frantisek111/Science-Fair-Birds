"""Build and reopen an isolated Windows still or prepare one editable landing take."""
import argparse
import json
from math import isfinite
import os
from pathlib import Path
import sys
from time import perf_counter

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import edit
import render
from v11 import angles, cinema
from v11.contract import OUTDOOR, STUDIES, WILDLIFE, Study


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", required=True, type=Path, help="Private film root")
    parser.add_argument("--out", required=True, type=Path, help="New folder inside Film/V11")
    parser.add_argument("--kind", choices=list(STUDIES), required=True)
    parser.add_argument("--frame", type=int)
    parser.add_argument("--angle", choices=tuple(angles.BY_NAME),
                        help="Use one of the five landing lenses at this still")
    parser.add_argument("--detail", choices=("hero", "draft"), default="hero")
    parser.add_argument("--component", choices=("all", "land", "product", "bird",
                                               "body", "grip", "desk", "hands"), default="all")
    parser.add_argument("--open-palms", action="store_true",
                        help="Show both hands at rest with an explicit diagnostic camera")
    parser.add_argument("--capture", type=Path, help="New V11 clean camera PNG for the desk")
    parser.add_argument("--words", action="store_true",
                        help="Private vocal curves from MapV2, never on a feeder capture")
    parser.add_argument("--tracked-words", action="store_true",
                        help="Use the earlier lens-following motion for a private comparison still")
    parser.add_argument("--clean-ending", action="store_true",
                        help="Omit the title, question and credit on an unlettered background study")
    parser.add_argument("--light", choices=("day", "sky", "neutral", "rake"), default="day")
    parser.add_argument("--weather", choices=tuple(cinema.SKIES), default="cloud",
                        help="Outdoor daylight from Snow Field, or Rocky Ridge for ridge")
    parser.add_argument("--sun-bearing", type=float,
                        help="World azimuth of the winter light in degrees from +X toward +Y")
    parser.add_argument("--mist", type=float, default=.014, help="Outdoor day scattering per metre")
    parser.add_argument("--bounce", type=float, default=1., help="Outdoor day snow return multiplier")
    parser.add_argument("--bounce-drop", type=float, default=cinema.BOUNCE_DROP,
                        help="World drop from aim to lower reflector in metres")
    parser.add_argument("--low-fill", type=float, default=1.,
                        help="Multiplier for the fixed, low, lateral outdoor return")
    parser.add_argument("--tray-return", type=float, default=0.,
                        help="Soft snow bounce up through the wire tray, 0 to 2")
    parser.add_argument("--room-return", choices=("corner", "wide", "none"), default="corner",
                        help="Return light on the observer's desk. Compare wide against W01")
    parser.add_argument("--room-window", choices=("soft", "sash"), default="soft",
                        help="Match W02 or admit a low winter key through the actual window")
    parser.add_argument("--room-route", choices=("gesture",),
                        help="Use the held phone, set down, key and saved row camera sequence")
    parser.add_argument("--openings", type=float, default=1.,
                        help="Multiplier for the fixed outdoor branch and eave highlights")
    parser.add_argument("--eave", choices=("current", "clear"),
                        help="Measure the original soft return or move it clear of the cabinet")
    parser.add_argument("--fir-spray", action="store_true",
                        help="Include the lower silver fir branch opposite the clear panels")
    parser.add_argument("--bank-needles", action="store_true",
                        help="Replace the distant conifer fans with instanced needled shoots")
    parser.add_argument("--camera", type=float, nargs=11,
                        help="Override with eye XYZ, aim XYZ, focus XYZ, mm and f-number")
    parser.add_argument("--opening-route", choices=("dawn",),
                        help="Low 32 mm garden, 76 mm orbit or 159 mm near-eye portrait")
    parser.add_argument("--exposure", type=float, default=-.36, help="AgX EV compensation")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--samples", type=int, default=24)
    parser.add_argument("--threshold", type=float, default=.023)
    parser.add_argument("--sharp", action="store_true", help="Diagnostic without defocus")
    parser.add_argument("--shutter", type=float, default=0, help="Exposure in frame units")
    parser.add_argument("--no-denoise", action="store_true")
    parser.add_argument("--build-only", action="store_true", help="Save and verify project only")
    parser.add_argument("--take", action="store_true",
                        help="After still review, prepare all keys for one proof angle")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if os.name != "nt" or not bpy.app.background or bpy.data.filepath:
        parser.error("Use an empty background instance of Blender on the Windows PC")
    if not 1 <= args.samples <= 4096 or args.width < 320 or args.width % 320 or args.width > 3840:
        parser.error("Choose positive samples and a long edge from 320 to 3840 in steps of 320")
    if not (0 <= args.shutter <= 1 and 0 < args.threshold <= .25 and -8 <= args.exposure <= 8):
        parser.error("Check the shutter, noise threshold and exposure")
    if not (0. <= args.mist <= .08 and 0. <= args.bounce <= 4. and 0. <= args.openings <= 4.):
        parser.error("Check the winter mist density, snow return and sky opening strengths")
    if not (.15 <= args.bounce_drop <= .85 and 0. <= args.low_fill <= 3.
            and 0. <= args.tray_return <= 2.):
        parser.error("Check the drop in metres and the rail and tray return multipliers")
    if args.sun_bearing is not None and not -180. <= args.sun_bearing <= 180.:
        parser.error("Choose a sun bearing between -180 and 180 degrees")
    if args.eave and (args.kind not in OUTDOOR or args.component != "all"
                      or args.light != "day" or args.openings <= 0. or args.take):
        parser.error("The eave measurement requires the complete day set and a live opening")
    if args.fir_spray and (args.kind not in OUTDOOR or args.component != "all"
                           or args.light != "day" or args.take):
        parser.error("Use a complete outdoor daylight study for the reflected fir")
    if args.bank_needles and (args.kind not in OUTDOOR or args.component not in ("land", "all")):
        parser.error("Use a scene with the outdoor garden for the conifer crowns")
    if ((args.openings != 1. or args.low_fill != 1. or args.bounce_drop != cinema.BOUNCE_DROP
         or args.tray_return or args.weather != "cloud" or args.sun_bearing is not None)
            and (args.kind not in OUTDOOR or args.light != "day")):
        parser.error("Use opening, reflector and weather controls only for exterior daylight studies")
    if args.camera and (not all(map(isfinite, args.camera)) or min(args.camera[-2:]) < .1):
        parser.error("Check the physical camera values")
    if ((args.room_return != "corner" or args.room_window != "soft")
            and (args.kind in OUTDOOR or args.light != "day")):
        parser.error("Use return and window controls only on the indoor day set")
    if args.angle:
        if args.camera or args.component == "land":
            parser.error("Use a landing angle only with a bird and no camera override")
        if args.frame is None:
            args.frame = angles.BY_NAME[args.angle].sample
        try:
            angles.choose(args.angle, args.kind, args.frame)
        except ValueError as exc:
            parser.error(str(exc))
    elif args.frame is None:
        args.frame = STUDIES[args.kind][1]
    if args.room_route:
        from v11.desk_lens import gesture
        try:
            gesture(args.kind, args.frame)
        except ValueError as exc:
            parser.error(str(exc))
        if (args.camera or args.angle or args.sharp or args.component != "all"
                or args.light != "day" or args.tracked_words):
            parser.error("Use the complete daylit desk and the original gesture camera")
    if not 0 <= args.frame < 2880:
        parser.error("Choose an absolute MapV2 picture in the edit")
    if args.opening_route:
        opening = {"garden": (0, 203), "product": (203, 348), "portrait": (348, 468)}
        first, stop = opening.get(args.kind, (0, 0))
        if args.angle or args.camera or args.take or not first <= args.frame < stop:
            parser.error("Use an opening route on an original garden, product or portrait picture "
                         "without --camera, --angle or --take")
    allowed = {"all"}
    if args.kind in OUTDOOR:
        allowed.add("land")
        if args.kind in ("garden", "product", "dusk", "titles"):
            allowed.add("product")
        if args.kind in WILDLIFE:
            allowed.update({"bird", "body", "grip"})
    else:
        allowed.update({"desk", "hands"})
    if args.component not in allowed:
        parser.error("Select a component supported by this camera")
    if args.clean_ending and (args.kind != "titles" or args.words):
        parser.error("A clean ending is an unlettered titles study only")
    if args.kind in ("departure", "titles"):
        from v11.ending import WINDOWS
        first, stop = WINDOWS[args.kind]
        isolated = "grip" if args.kind == "departure" else "product"
        if (not first <= args.frame < stop or args.camera or args.angle or args.sharp
                or args.take or args.capture is not None
                or (args.component, args.light) not in (("all", "day"), (isolated, "neutral"),
                                                      (isolated, "rake"))):
            parser.error(f"Keep the original {args.kind} lens at pictures {first}–{stop-1} "
                         f"with daylight, or inspect {isolated} in neutral or rake light")
    if args.kind in ("visits", "dusk"):
        from v11.visits import episode
        try:
            episode(args.kind, args.frame)
        except ValueError as exc:
            parser.error(str(exc))
        isolated = "grip" if args.kind == "visits" else "product"
        if (args.camera or args.angle or args.take or args.sharp or args.capture is not None
                or args.sun_bearing is not None
                or (args.component, args.light) not in (("all", "day"), (isolated, "neutral"),
                                                      (isolated, "rake"))):
            parser.error(f"Keep the montage camera and its daylight sweep, "
                         f"or inspect {isolated} in neutral or rake light")
    if args.kind == "feeding":
        from v11.feeding import FIRST, STOP
        if not FIRST <= args.frame < STOP or args.component not in ("all", "grip"):
            parser.error("Use --kind feeding with the bird and its tray at pictures 755–942")
    if args.kind in ("lens", "record"):
        from v11.detection import CAPTURE, WINDOWS
        first, stop = WINDOWS[args.kind]
        if (not first <= args.frame < stop or args.component not in ("all", "grip")
                or args.camera or args.angle or args.sharp or args.capture is not None):
            parser.error(f"Choose the unmodified {args.kind} lens with bird and tray "
                         f"at pictures {first}–{stop-1}")
        if args.frame >= CAPTURE and args.shutter:
            parser.error("Keep the fixed photograph at zero shutter")
    if args.words:
        from v11.desk_lens import hourly
        graph = args.component == "desk" and hourly(args.kind, args.frame)
        if args.kind == "capture" or not (graph or args.component in ("all", "bird", "grip", "product")):
            parser.error("Keep the camera capture and isolated construction tests clean")
    if args.tracked_words and (not args.words or args.take):
        parser.error("Use --tracked-words only with --words on an individual study")
    if args.take:
        flags = set(sys.argv[:sys.argv.index("--")])
        if (bpy.app.version[:3] != (5, 1, 2)
                or not {"--factory-startup", "--disable-autoexec"} <= flags
                or flags & {"-y", "--enable-autoexec"}):
            parser.error("Prepare a take in a fresh Windows Blender 5.1.2 with scripts disabled")
        if (not args.build_only or not args.angle or args.light != "day"
                or args.component != "all" or not args.words or args.sharp
                or not args.shutter or args.detail != "hero"):
            parser.error("A take requires a full hero daylight setup, angle, words, focus, "
                         "nonzero shutter and --build-only")
    if args.open_palms and (args.component != "hands" or not args.camera):
        parser.error("Use --open-palms with --component hands and an explicit --camera")
    if args.component == "hands":
        if args.light not in ("neutral", "rake"):
            parser.error("Choose neutral or rake light for the isolated hands")
        if args.capture is not None:
            parser.error("Omit --capture when inspecting the hands alone")
    if args.component in ("product", "bird", "body", "grip") and args.light in ("sky", "day"):
        parser.error("Choose neutral or rake light when isolating a model from the garden")
    if args.component == "land" and args.kind in WILDLIFE and not args.camera:
        parser.error("Set an explicit camera when isolating terrain from the bird")
    args.home = args.home.resolve()
    root = (args.home/"Film"/"V11").resolve()
    if (not root.is_relative_to(args.home) or not (root/"Library").is_dir()
            or root.is_relative_to(HERE.parent.parent)):
        parser.error("Choose the private Windows film root with a V11 Library")
    if args.out.is_absolute() or args.out.drive or ".." in args.out.parts:
        parser.error("Use a new child folder in Tests or Stills")
    dest = (root/args.out).resolve()
    if (not dest.is_relative_to(root) or dest == root
            or dest.relative_to(root).parts[0] not in ("Tests", "Stills")
            or len(dest.relative_to(root).parts) < 2 or dest.exists()):
        parser.error("Use an unused V11 Tests or Stills study folder")
    if args.take and not dest.is_relative_to(root/"Tests"):
        parser.error("Keep proof sources in the Windows Tests directory")
    # Keep the older silhouette available only as a comparison under Tests.
    # Any outdoor presentation with the bank uses instanced individual needles.
    if args.take or (dest.is_relative_to(root/"Stills") and args.kind in OUTDOOR
                     and args.component in ("land", "all")):
        args.bank_needles = True
    if args.kind not in OUTDOOR and args.component != "hands":
        if args.capture is None:
            parser.error("Supply the clean V11 1068 photograph")
        args.capture = args.capture.resolve()
        if (not args.capture.is_relative_to(root) or not args.capture.is_file()
                or args.capture.name != "001068.png"):
            parser.error("Select a V11 clean 001068.png")
        try:
            _sensor(args.capture, render.signature(args.home/"Private"/"MapV2"/"edit.json"))
        except ValueError as exc:
            parser.error(str(exc))
    return args, root, dest


def _sensor(path, clock):
    receipt = path.with_name("study.json")
    if not receipt.is_file():
        raise ValueError("The V11 1068 capture must have a study receipt")
    ref = json.loads(receipt.read_text(encoding="utf-8"))
    if (path.name != "001068.png" or ref.get("kind") != "capture"
            or ref.get("component") != "all" or ref.get("frame") != 1068
            or ref.get("clock") != clock or ref.get("words", True)
            or ref.get("picture") != render.signature(path)):
        raise ValueError("The supplied picture does not match the clean feeder study")
    return dict(picture=ref["picture"], layout_sha256=ref.get("fir_bank", {}).get("layout_sha256"))


def display_capture(scene):
    """Follow the actual linked sensor image. A sleeping phone can have no picture."""
    if scene.get("Study") not in ("phone", "desk") or scene.get("Component") == "hands":
        return None
    records = []
    for image in bpy.data.images:
        if not image.users or image.source != 'FILE' or image.packed_file:
            continue
        path = Path(bpy.path.abspath(image.filepath, library=image.library))
        if path.name == "001068.png":
            records.append(_sensor(path.resolve(strict=True), scene["MapV2"]))
    if not records:
        return None
    if len(records) != 1 or records[0]["picture"] != scene.get("Capture SHA256"):
        raise ValueError("Check the single original capture on the handset")
    return records[0]


def presentation(study):
    """Keep control foliage out of the selected photographs, including phone plates."""
    if study["kind"] in OUTDOOR and study["component"] in ("land", "all"):
        source = study.get("fir_bank", {})
    elif any(name == "001068.png" for name, size in study["maps"]):
        source = study.get("display_capture", {})
    else:
        return
    if not source or not source.get("layout_sha256"):
        raise ValueError("Use --bank-needles on the outdoor study or its clean 1068 capture "
                         "before printing in Stills")


def configure(ctx, a):
    scene = ctx.scene
    scene.name = "V11 | " + ctx.kind.title()
    scene.frame_start, scene.frame_end = ctx.first, ctx.last
    scene.frame_set(ctx.frame)
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.
    scene.unit_settings.length_unit = "METERS"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = a.exposure
    scene.view_settings.gamma = 1.
    settings = render.settings(scene, "still", a.samples, a.width)
    settings["threshold"] = a.threshold
    cycles = scene.cycles
    cycles.adaptive_threshold = a.threshold
    cycles.adaptive_min_samples = min(8, a.samples)
    cycles.max_bounces = 9
    cycles.transmission_bounces = 8
    cycles.glossy_bounces = 5
    cycles.diffuse_bounces = 3
    cycles.transparent_max_bounces = 24
    cycles.use_denoising = not a.no_denoise
    cycles.sample_clamp_indirect = 8.
    scene.render.use_persistent_data = False
    scene.render.use_motion_blur = bool(a.shutter)
    scene.render.motion_blur_shutter = a.shutter
    scene.render.filepath = "//Frames/"
    for picture, label in ((ctx.frame, ctx.kind.title()), (489, "Launch"),
                           (682, "First contact"), (684, "Second contact"),
                           (1068, "Lens capture"), (1214, "Screen tap"), (1382, "Enter")):
        if ctx.first <= picture <= ctx.last:
            scene.timeline_markers.new(label, frame=picture)
    return settings


def _outside(ctx, a):
    if a.component in ("all", "product", "grip"):
        from v11 import product
        ctx.product = product.build(ctx)
    if a.component in ("all", "land"):
        from v11 import environment
        ctx.garden = environment.build(ctx, ridge=a.weather == "ridge")
        if a.bank_needles:
            from v11 import fir_bank
            fir_bank.build(ctx.garden)
        if a.fir_spray:
            from v11 import spray
            spray.build(ctx.garden)
    if ctx.kind in WILDLIFE and a.component != "land":
        from v11 import anatomy
        actor = ctx
        if ctx.kind == "feeding":
            from v11 import feeding
            actor = feeding.actor_keys(ctx)
        ctx.bird = anatomy.build(actor)
        if a.component != "body":
            from v11 import feathers
            ctx.plumage = feathers.build(ctx)
        if ctx.product is not None:
            from v11 import impact
            ctx.frost = impact.build(ctx)


def populate(ctx, a):
    if a.room_route:
        from v11 import desk_lens
        desk_lens.configure(ctx)
    if a.angle:
        ctx.scene["Angle"] = a.angle
    if a.opening_route:
        ctx.scene["Opening route"] = a.opening_route
    if ctx.kind in ("lens", "record"):
        from v11 import detection
        physical = detection.exposure(ctx)
        _outside(physical, a)
        detection.hold(ctx, physical)
    elif ctx.kind in ("visits", "dusk"):
        from v11 import visits
        visits.configure(ctx)
        _outside(ctx, a)
        if ctx.kind == "dusk":
            visits.after_visit(ctx)
    elif ctx.kind in ("departure", "titles"):
        from v11 import ending, visits
        ending.configure(ctx, a.clean_ending)
        _outside(ctx, a)
        if ctx.kind == "titles":
            visits.after_visit(ctx)
    elif ctx.kind in OUTDOOR:
        _outside(ctx, a)
    elif a.component == "hands":
        from v11 import hand
        ctx.hands = hand.build(ctx, neutral=True) if a.open_palms else hand.build(ctx)
    else:
        from v11 import interior
        ctx.room = interior.build(ctx)
        if a.component != "desk":
            from v11 import hand
            ctx.hands = hand.build(ctx)
    camera_override = None
    if a.camera:
        v = a.camera
        camera_override = cinema.fixed(v[:3], v[3:6], v[6:9], v[9], v[10])
    cinema.light(ctx, a.light, a.mist, a.bounce, a.openings, a.bounce_drop, a.low_fill,
                 a.room_return, a.weather, a.room_window, a.eave)
    if a.tray_return:
        cinema.tray_return(ctx, a.tray_return)
    if a.sun_bearing is not None:
        ctx.garden.sun = cinema.aim_daylight(ctx.scene, a.sun_bearing)
    if ctx.kind in ("visits", "dusk") and a.light == "day":
        ctx.garden.sun = visits.sweep(ctx)
    ctx.camera = cinema.camera(ctx, camera_override, a.sharp)
    if ctx.kind == "titles" and not a.clean_ending:
        ending.inscription(ctx)
    if a.words:
        from v11 import lettering
        ctx.scene["Word motion"] = "tracked" if a.tracked_words else "scene"
        ctx.pages = lettering.bake(ctx, a.home, camera_override)
    ctx.scene.frame_set(ctx.frame)
    bpy.context.view_layer.update()


def validate(scene, frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    if not scene.camera or not scene.camera.animation_data:
        raise ValueError("Missing editable study lens")
    if scene.render.engine != "CYCLES" or scene.view_settings.view_transform != "AgX":
        raise RuntimeError("Incorrect render or colour configuration")
    if not any(o.type in {"MESH", "CURVES", "CURVE"} and not o.hide_render
               for o in scene.objects):
        raise ValueError("No visible subject in the study")
    for item in scene.objects:
        if any(not isfinite(n) for row in item.matrix_world for n in row):
            raise ValueError("Invalid transform on " + item.name)
    files = []
    for image in bpy.data.images:
        if not image.users or image.source != 'FILE' or image.packed_file:
            continue
        path = Path(bpy.path.abspath(image.filepath, library=image.library))
        if not path.is_file():
            raise FileNotFoundError(f"Missing linked map {image.name}")
        files.append([path.name, path.stat().st_size])
    for font in bpy.data.fonts:
        if not font.users or font.packed_file or font.filepath in ("", "<builtin>"):
            continue
        if not Path(bpy.path.abspath(font.filepath, library=font.library)).is_file():
            raise FileNotFoundError("Missing typeface " + font.name)
    return sorted(files)


def outside_inputs(home):
    """Linked textures and typefaces can change without altering a .blend file."""
    assets = {}
    for kind, group in (("map", bpy.data.images), ("font", bpy.data.fonts)):
        for item in group:
            if not item.users or item.packed_file:
                continue
            if kind == "map" and item.source != 'FILE':
                continue
            if kind == "font" and item.filepath in ("", "<builtin>"):
                continue
            path = Path(bpy.path.abspath(item.filepath, library=item.library)).resolve(strict=True)
            if path not in assets:
                assets[path] = [kind, path.name, render.signature(path)]
    for path in (home/"Private"/"MapV2"/"words.json", home/"Private"/"OwnerV1"/"Timing.lrc"):
        assets[path] = ["cue", path.name, render.signature(path)]
    return sorted(assets.values())


def source_signatures(kind, component, words):
    """Keep the saved and reopened checks in step, including the illustrated visits."""
    modules = [*sorted(HERE.glob("*.py")), HERE.parent/"render.py", HERE.parent/"edit.py"]
    if kind in ("phone", "desk") and component in ("all", "desk"):
        modules.append(HERE.parent/"records.py")
    if words:
        modules.extend(HERE.parent/name for name in ("check_words.py", "score.py", "type_design.py"))
    signatures = {path.name: render.signature(path) for path in modules}
    if len(signatures) != len(modules):
        raise ValueError("Check for duplicate module names in the V11 study")
    return signatures


def still_handles(kind, frame):
    floor = 0
    if kind == "departure":
        from v11.ending import WINDOWS
        # The desk cut hides a new pose. Never interpolate a pi rotation
        # from the previous indoor frame into the first shutter sample.
        floor = WINDOWS[kind][0]
    return max(floor, frame-1), min(2879, frame+1)


def run():
    args, root, dest = arguments()
    before = perf_counter()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cards = render.optix()
    mapping = args.home/"Private"/"MapV2"/"edit.json"
    timeline = edit.read(mapping)
    first, last = still_handles(args.kind, args.frame)
    if args.take or args.room_route or args.kind in (
            "lens", "record", "visits", "dusk", "departure", "titles"):
        from v11.check_bird import CLOCK
        if render.signature(mapping) != CLOCK:
            raise ValueError("Check the verified MapV2 edit")
    if args.take:
        cut = angles.BY_NAME[args.angle]
        first, last = cut.first-1, cut.stop
    ctx = Study(bpy.context.scene, root/"Library", args.kind, args.frame, first, last, timeline,
                detail=args.detail, capture=args.capture)
    settings = configure(ctx, args)
    populate(ctx, args)
    maps = validate(ctx.scene, args.frame)
    scene = ctx.scene
    scene["Production"] = "The Hidden Hours / V11"
    scene["Study"] = ctx.kind
    scene["Picture"] = ctx.frame
    scene["Component"] = args.component
    scene["MapV2"] = render.signature(mapping)
    if args.fir_spray:
        scene["Fir spray"] = "Lower silver fir"
    if args.eave:
        scene["Eave placement"] = args.eave
    if args.capture:
        scene["Capture SHA256"] = render.signature(args.capture)
    recipe = dict(kind=ctx.kind, component=args.component, light=args.light, frame=ctx.frame,
                  version=bpy.app.version_string, settings=settings, exposure=args.exposure,
                  shutter=args.shutter, detail=args.detail, sharp=args.sharp, words=args.words,
                  denoise=not args.no_denoise, clock=scene["MapV2"], devices=cards, maps=maps,
                  objects=len(scene.objects), meshes=len(bpy.data.meshes),
                  code=source_signatures(ctx.kind, args.component, args.words))
    if args.words:
        recipe["word_motion"] = scene["Word motion"]
    if args.kind not in OUTDOOR and args.component in ("all", "desk"):
        recipe["display_capture"] = display_capture(scene)
        if dest.is_relative_to(root/"Stills"):
            presentation(recipe)
    if args.kind in OUTDOOR and args.light == "day":
        recipe["mist_per_m"], recipe["bounce_scale"] = args.mist, args.bounce
        recipe["opening_scale"] = args.openings
        recipe["bounce_drop_m"], recipe["low_fill_scale"] = args.bounce_drop, args.low_fill
        recipe["tray_return_scale"] = args.tray_return
        recipe["daylight"] = cinema.openings_in(scene)
        recipe["winter_sky"] = cinema.sun_in(scene)
        expected = 1 + int(args.bounce > 0) + (2+int(args.low_fill > 0))*int(args.openings > 0)
        if len(recipe["daylight"]) != expected + int(args.tray_return > 0):
            raise ValueError("Check the number of outdoor lights in this comparison")
    if args.camera:
        recipe["camera_override"] = args.camera
    if args.angle:
        recipe["angle"] = args.angle
    if args.opening_route:
        recipe["opening_route"] = args.opening_route
    if args.room_route:
        recipe["gesture_cut"] = scene["Gesture cut"]
    if args.take:
        scene.timeline_markers.new("First picture", frame=cut.first)
        scene.timeline_markers.new("Out (exclusive)", frame=cut.stop)
        scene["Landing take"] = cut.name
        recipe["take"] = dict(first=cut.first, stop=cut.stop)
        recipe["linked"] = outside_inputs(args.home)
    if hasattr(ctx, "frost"):
        recipe["dry_half_width_m"] = ctx.frost.collection["dry_half_width_m"]
    if args.component == "hands":
        recipe["open_palms"] = args.open_palms
        if not args.open_palms:
            recipe["hand_surfaces"] = {str(f): ctx.hands.checks[f] for f in ctx.frames}
    print("Constructed", ctx.kind, recipe["objects"], "objects in",
          round(perf_counter()-before, 2), "seconds", flush=True)
    dest.mkdir(parents=True, exist_ok=False)
    project = dest/(ctx.kind+".blend")
    if "FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(project), compress=True):
        raise RuntimeError("Could not save study")
    if "FINISHED" not in bpy.ops.wm.open_mainfile(filepath=str(project), load_ui=False,
                                                 use_scripts=False):
        raise RuntimeError("Could not reopen study")
    scene = bpy.context.scene
    if "winter_sky" in recipe and recipe["winter_sky"] != cinema.sun_in(scene):
        raise RuntimeError("The winter sun or measured sky changed after saving")
    if "daylight" in recipe and recipe["daylight"] != cinema.openings_in(scene):
        raise ValueError("The fixed daylight rig changed on reopening")
    if (scene.get("MapV2") != recipe["clock"] or scene.get("Picture") != args.frame
            or scene.get("Angle") != args.angle
            or scene.get("Opening route") != args.opening_route
            or scene.get("Eave placement") != args.eave
            or scene.get("Fir spray") != ("Lower silver fir" if args.fir_spray else None)
            or scene.get("Word motion") != recipe.get("word_motion")
            or display_capture(scene) != recipe.get("display_capture")
            or validate(scene, args.frame) != maps or len(scene.objects) != recipe["objects"]):
        raise RuntimeError("The study changed across save and reopen")
    if ("hand_surfaces" in recipe
            and json.loads(scene["Hand surface measurements"]) != recipe["hand_surfaces"]):
        raise RuntimeError("Hand surface measurements changed across save and reopen")
    if "daylight" in recipe and args.component == "all" and ctx.kind in ("garden", "product"):
        recipe["window_reflections"] = cinema.reflected_openings(scene)
    if args.eave:
        recipe["eave"] = cinema.eave_in(scene, args.eave)
    if args.fir_spray:
        from v11 import spray
        recipe["fir_spray"] = spray.inspect(scene)
    if args.bank_needles:
        from v11 import fir_bank
        recipe["fir_bank"] = fir_bank.inspect(scene)
    if dest.is_relative_to(root/"Stills"):
        presentation(recipe)
    if ctx.kind == "feeding":
        from v11 import feeding
        recipe["feeding_survey"] = feeding.inspect(scene)
    if ctx.kind in ("lens", "record"):
        from v11 import detection
        recipe["detection_survey"] = detection.inspect(scene)
    if ctx.kind in ("visits", "dusk"):
        from v11 import visits
        recipe["visit_survey"] = visits.inspect(scene)
    if ctx.kind in ("departure", "titles"):
        from v11 import ending
        recipe["ending_survey"] = ending.inspect(scene, args.clean_ending)
    if args.kind not in OUTDOOR and args.component in ("all", "desk"):
        from v11 import desk_lens
        recipe["room_return"] = args.room_return if args.light == "day" else None
        recipe["room_window"] = args.room_window if args.light == "day" else None
        if args.room_window == "sash":
            recipe["sash"] = cinema.sash_in(scene)
        recipe["display_survey"] = desk_lens.inspect(scene)
        if args.room_route:
            recipe["gesture_survey"] = desk_lens.gesture_survey(scene, ctx)
    if args.words:
        from v11 import lettering
        recipe["lettering"] = lettering.inspect(scene, ctx.pages)
    if ctx.kind == "titles":
        ending.spacing(recipe)
    if args.take and (scene.get("Landing take") != cut.name
                      or (scene.frame_start, scene.frame_end) != (first, last)
                      or outside_inputs(args.home) != recipe["linked"]):
        raise ValueError("Check the landing take handles and linked media after reopen")
    recipe["project"] = render.signature(project)
    recipe["build_and_reopen"] = round(perf_counter()-before, 3)
    camera = scene.camera
    recipe["camera"] = dict(eye=list(camera.location), lens=camera.data.lens,
                            stop=camera.data.dof.aperture_fstop,
                            focus=camera.data.dof.focus_distance)
    if not args.build_only:
        print("Reopened", project.name, recipe["camera"], flush=True)
        render.optix()
        start = perf_counter()
        temp = dest/"developing.png"
        scene.render.filepath = str(temp)
        if ("FINISHED" not in bpy.ops.render.render(write_still=True)
                or not render.complete(temp, settings)):
            raise RuntimeError("Incomplete RGB16 picture")
        photo = dest/f"{args.frame:06d}.png"
        temp.rename(photo)
        recipe["render_seconds"] = round(perf_counter()-start, 3)
        recipe["picture"] = render.signature(photo)
    with (dest/"study.json").open("x", encoding="utf-8") as file:
        json.dump(recipe, file, indent=2)
    print("Verified", project.name, args.frame, "seconds",
          round(perf_counter()-before, 3), flush=True)


if __name__ == "__main__":
    run()
