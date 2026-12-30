"""Develop one build-only still in a fresh Windows process without resaving its scene."""
import argparse
from hashlib import sha256
import json
from math import isclose
import os
from pathlib import Path
import sys
from time import perf_counter

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import edit
import render
from v11 import cinema, stage
from v11.contract import FPS, STUDIES, Study


VOICE = "Voice | In the scene"


def _folder(root, name):
    if name.is_absolute() or name.drive or ".." in name.parts:
        raise ValueError("Use a relative V11 study directory")
    folder = (root/name).resolve()
    rel = folder.relative_to(root)
    if len(rel.parts) < 2 or rel.parts[0] not in ("Tests", "Stills"):
        raise ValueError("Use a private V11 Tests or Stills directory")
    return folder


def _project(home, src):
    receipt = src/"study.json"
    if receipt.resolve().parent != src:
        raise ValueError("Keep the receipt with the saved study")
    study = json.loads(receipt.read_text(encoding="utf-8"))
    kind = study["kind"]
    if (kind not in STUDIES or "picture" in study or study["version"] != bpy.app.version_string
            or study["clock"] != render.signature(home/"Private"/"MapV2"/"edit.json")):
        raise ValueError("Require a build-only study with the same Blender and edit")
    if study["code"] != stage.source_signatures(kind, study["component"], study["words"]):
        raise ValueError("Use the exact source checkout that built this study")
    blend = (src/(kind+".blend")).resolve(strict=True)
    if blend.parent != src or render.signature(blend) != study["project"]:
        raise ValueError("Study project changed on disk")
    return study, blend


def _scene(study, blend):
    if "FINISHED" not in bpy.ops.wm.open_mainfile(filepath=str(blend), load_ui=False,
                                                 use_scripts=False):
        raise RuntimeError("Could not load the saved study")
    scene = bpy.context.scene
    f = study["frame"]
    if (scene.get("MapV2") != study["clock"] or scene.get("Picture") != f
            or scene.get("Study") != study["kind"] or scene.get("Component") != study["component"]
            or scene.get("Angle") != study.get("angle")
            or scene.get("Opening route") != study.get("opening_route")
            or scene.get("Gesture cut") != study.get("gesture_cut")
            or scene.get("Eave placement") != study.get("eave", {}).get("placement")
            or scene.get("Fir spray") != ("Lower silver fir" if "fir_spray" in study else None)
            or scene.get("Word motion") != study.get("word_motion")
            or stage.display_capture(scene) != study.get("display_capture")
            or len(scene.objects) != study["objects"] or stage.validate(scene, f) != study["maps"]):
        raise ValueError("Saved objects, camera, maps or scene identity changed")
    size = study["settings"]
    if (scene.render.resolution_x != size["width"] or scene.render.resolution_y != size["height"]
            or scene.render.resolution_percentage != 100 or scene.cycles.samples != size["samples"]
            or scene.cycles.device != 'GPU' or scene.render.use_simplify
            or scene.render.use_sequencer or scene.render.image_settings.file_format != 'PNG'):
        raise ValueError("Unexpected settings on the saved still")
    if "eave" in study and cinema.eave_in(scene, study["eave"]["placement"]) != study["eave"]:
        raise ValueError("The soft eave return or cabinet changed after the first measurement")
    if "fir_bank" in study or "Fir bank" in scene:
        from v11 import fir_bank
        if fir_bank.inspect(scene) != study.get("fir_bank"):
            raise ValueError("The instanced conifer shoots changed after the first measurement")
    return scene


def limit(scene, edge):
    """Use a Cycles compilation limit. Leave original scenery and linked files intact."""
    if edge:
        scene.render.use_simplify = True
        scene.cycles.texture_limit_render = str(edge)
        if scene.cycles.texture_limit_render != str(edge):
            raise RuntimeError("Cycles did not accept the requested texture limit")
    # Keep neither the persistent render data nor the acceleration cache after
    # a single frame. A moving project can make a separate persistence decision.
    scene.render.use_persistent_data = False


def _digest(value):
    data = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256(data.encode("utf-8")).hexdigest()


def _paired_start():
    flags = set(sys.argv[:sys.argv.index("--")])
    return (bpy.app.version[:3] == (5, 1, 2)
            and {"--factory-startup", "--disable-autoexec"} <= flags
            and not flags & {"-y", "--enable-autoexec"})


def _pair_folder(args, root, src, dest):
    if not _paired_start():
        raise ValueError("Pair stills in a fresh Windows Blender 5.1.2 with scripts disabled")
    lettered = _folder(root, args.clean_of)
    if (not args.home.is_absolute() or root.drive.startswith(chr(92))
            or not lettered.is_relative_to(root/"Tests") or not lettered.is_dir()
            or any(root/name != folder for name, folder in
                   ((args.input, src), (args.clean_of, lettered), (args.out, dest)))
            or src.is_relative_to(lettered) or lettered.is_relative_to(src)
            or dest.is_relative_to(lettered) or os.path.lexists(dest)):
        raise ValueError("Use separate private build, lettered Tests and fresh output folders")
    return lettered


def _identity(home, root, src, folder, study):
    # Bind the named print to its build receipt and the bytes of external maps,
    # typefaces and timing inputs. A copied or renamed print is a different job.
    if render.signature(home/"Private"/"MapV2"/"edit.json") != study["clock"]:
        raise ValueError("The study edit changed")
    return dict(build=render.signature(src/"study.json"),
                linked=_digest(stage.outside_inputs(home)), exposure=_digest(study),
                folder=_digest(folder.relative_to(root).as_posix().casefold()))


def _match(folder, study):
    receipt = folder/"study.json"
    photo = folder/f"{study['frame']:06d}.png"
    if any(p.resolve(strict=True) != p for p in (receipt, photo)):
        raise ValueError("Keep the original lettered receipt and PNG together")
    data = receipt.read_bytes()
    printed = json.loads(data)
    if not {"picture", "pair", "fresh_load_s", "render_seconds"} <= printed.keys():
        raise ValueError("Use an original lettered print from develop.py with a pair record")
    signature = printed.pop("picture")
    # Exactly the ordinary develop receipt, apart from the two process timings.
    for key in ("fresh_load_s", "render_seconds"):
        if not 0 <= printed.pop(key) < float("inf"):
            raise ValueError("Incomplete lettered exposure")
    if (_digest(printed) != _digest(study) or not render.complete(photo, study["settings"])
            or render.signature(photo) != signature):
        raise ValueError("Lettered PNG, build, source, settings or texture limit changed")
    return dict(receipt=sha256(data).hexdigest(), picture=signature)


def _check_camera(scene, study):
    frame = study["frame"]
    camera = scene.camera
    dof = camera.data.dof
    optics = dict(eye=list(camera.location), lens=camera.data.lens,
                  stop=dof.aperture_fstop, focus=dof.focus_distance)
    r, settings = scene.render, study["settings"]
    if ("Landing take" in scene or scene.frame_current != frame
            or (scene.frame_start, scene.frame_end) != stage.still_handles(study["kind"], frame)
            or optics != study["camera"] or type(study["sharp"]) is not bool
            or dof.use_dof == study["sharp"]
            or r.fps != FPS or r.fps_base != 1 or r.use_motion_blur != bool(study["shutter"])
            or not isclose(r.motion_blur_shutter, study["shutter"], abs_tol=1.e-6)
            or not isclose(scene.view_settings.exposure, study["exposure"], abs_tol=1.e-6)
            or scene.cycles.use_denoising != study["denoise"]
            or not isclose(scene.cycles.adaptive_threshold, settings["threshold"], abs_tol=1.e-6)
            or settings["depth"] != 16 or r.image_settings.color_depth != '16'
            or r.image_settings.color_mode != 'RGB' or settings["stage"] != "still"):
        raise ValueError("Check the original still, shutter, camera and Cycles settings")


def _label(obj, indoor, titles):
    """Keep installed lettering, device graphics and the known private inscription."""
    if not obj.parent or not obj.active_material or obj.active_material.name.startswith("Voice |"):
        return False
    if indoor:
        return ((obj.name.startswith(("Phone | ", "Notebook | ")) and "ink_mm" in obj)
                or (obj.name.startswith("Ink | ") and obj.data.name.startswith("Legend | ")))
    if titles:
        from v11 import ending
        if ending.valid_line(obj):
            return True
    return (obj.name == "Scorched wordmark" and obj.data.name == "Installed cover lettering"
            and obj.data.body == "BIRDFY")


def _isolate(scene, ctx, pages):
    layer = bpy.context.view_layer
    voice = scene.collection.children.get(VOICE)
    group = layer.layer_collection.children.get(VOICE)
    if (len(bpy.data.scenes) != 1 or len(scene.view_layers) != 1 or not layer.use
            or not voice or not group or group.collection != voice
            or [c for c in bpy.data.collections if c.name.startswith("Voice |")] != [voice]
            or voice.library or voice.users != 1 or voice.children
            or getattr(voice, "animation_data", None)
            or voice.hide_render or voice.hide_viewport or group.exclude or group.indirect_only
            or group.holdout or group.hide_viewport):
        raise ValueError("Require one independent, included vocal collection at scene root")
    expected = {"Voice | %02d.%02d" % (p.line, p.part): (p.line, p.part) for p in pages}
    if (set(voice.objects.keys()) != set(expected)
            or len(voice.objects) != len(expected) or len(expected) != len(pages)):
        raise ValueError("Expected only the original cue objects, including both handles")
    indoor = ctx.kind in ("phone", "desk")
    titles = ctx.kind == "titles" and scene["Study"] == "titles" and scene.get("Inscription")
    fonts, disclosures = set(), set()
    for obj in bpy.data.objects:
        if obj.name in expected:
            if (obj.type != 'FONT' or obj.data.name != obj.name
                    or (obj.get("Cue"), obj.get("Part")) != expected[obj.name]
                    or obj.users_collection != (voice,) or obj.users != 1 or obj.data.users != 1
                    or not obj.active_material or obj.active_material.users != 1
                    or not obj.visible_camera):
                raise ValueError("Shared, missing or unexpected vocal curve")
        elif "Cue" in obj or "Part" in obj or obj.name.startswith("Voice |"):
            raise ValueError("Unexpected vocal object outside the collection")
        elif obj.type == 'FONT':
            if (obj.data.name.startswith("Voice |") or obj.data.animation_data
                    or not _label(obj, indoor, titles) or obj.name not in scene.objects):
                raise ValueError("Unrecognised lettering outside the vocal collection")
            if obj.data.body == "Demonstration data" and not obj.hide_render and obj.visible_camera:
                disclosures.add(obj.name)
        if obj.type == 'FONT':
            fonts.add(obj.data)
    if fonts != {c for c in bpy.data.curves if isinstance(c, bpy.types.TextCurve)}:
        raise ValueError("Unexpected unassigned text data")
    if indoor:
        from v11 import interaction
        required = {"Notebook | Disclosure"}
        if interaction.sample(ctx, ctx.frame).display != "asleep":
            required.add("Phone | Disclosure")
        if (scene.get("Visits") != "Demonstration data"
                or not required <= disclosures & set(layer.objects.keys())):
            raise ValueError("Missing demonstration disclosure on an active display")
    return group


def _exclude(home, root, scene, study):
    from v11 import lettering
    _check_camera(scene, study)
    ctx = Study(scene, root/"Library", study["kind"], study["frame"],
                scene.frame_start, scene.frame_end, edit.read(home/"Private"/"MapV2"/"edit.json"))
    pages = [p for p in lettering.read(ctx, home) if p.first <= ctx.last and p.stop > ctx.first]
    group = _isolate(scene, ctx, pages)
    survey = lettering.inspect(scene, pages)
    if _digest(survey) != _digest(study["lettering"]) or len(survey["visible"]) != 1:
        raise ValueError("Require one confirmed visible page on this picture")
    active = survey["visible"][0]
    viewed = bpy.context.view_layer
    names = set(viewed.objects.keys())
    if "Voice | %02d.%02d" % (active["line"], active["part"]) not in names:
        raise ValueError("Active page missing from the photographed layer")
    keep = names - set(group.collection.objects.keys())
    # hide_render on each object is animated. Exclude the whole collection
    # for every shutter sample, including pages keyed on either handle.
    group.exclude = True
    viewed.update()
    _check_exclusion(keep)
    return keep


def _check_exclusion(keep):
    layer = bpy.context.view_layer
    if not layer.layer_collection.children[VOICE].exclude or set(layer.objects.keys()) != keep:
        raise ValueError("Check that only the vocal curves left the photographed layer")


def _clean_receipt(study, source, root, dest):
    """Keep only digests, controls and numeric identifiers. Never copy a text body."""
    page = study["lettering"]["visible"][0]
    return dict(words=False, vocals_excluded=True, visible_pages=0,
                excluded_pages=study["lettering"]["pages"],
                clean_of={**study["pair"], **source,
                          "page": [page[k] for k in ("line", "part", "first", "stop")]},
                folder=_digest(dest.relative_to(root).as_posix().casefold()),
                code=_digest(study["code"]), devices=_digest(study["devices"]),
                settings={k: study["settings"][k] for k in
                          ("width", "height", "depth", "samples", "threshold")},
                **{k: study[k] for k in ("clock", "project", "frame", "camera", "shutter",
                                         "exposure", "sharp", "denoise", "texture_limit")})


def _day_comparison(scene, study, plain):
    """Limit reference prints to the original unlettered exterior and its camera."""
    _check_camera(scene, study)
    if (study["component"] != "all" or study["light"] != "day" or study["words"]
            or study.get("winter_sky") != cinema.sun_in(scene)
            or study.get("daylight") != cinema.openings_in(scene)
            or scene.view_settings.look != "AgX - Medium High Contrast"
            or scene.view_settings.gamma != 1.):
        raise ValueError("Compare only standard unlettered exterior daylight photographs")
    if not plain:
        return
    if study["kind"] not in ("portrait", "capture"):
        raise ValueError("Only compare dark feather reflections at the branch or feeder lens")
    mat = bpy.data.materials["Parus major | Hood and breast"]
    gain = mat.node_tree.nodes["Black feather reflections"]
    if (gain.operation != "MULTIPLY" or not gain.inputs[0].is_linked
            or gain.inputs[1].is_linked or gain.inputs[1].default_value != 1.
            or len(gain.outputs[0].links) != 3):
        raise ValueError("Check the original black feather material")
    gain.inputs[1].default_value = 0.
    bpy.context.view_layer.update()


def _tray_comparison(scene, study, scale):
    """Keep the original lights in the receipt and add exactly one new patch in memory."""
    if study["tray_return_scale"] != 0. or bpy.context.scene != scene:
        raise ValueError("Compare the original scene with the tray return switched off")
    lamp = cinema.tray_return(bpy.context, scale)
    bpy.context.view_layer.update()
    before = study["daylight"]
    after = cinema.openings_in(scene)
    if (lamp.name not in after or lamp.name in before
            or {k: v for k, v in after.items() if k != lamp.name} != before
            or len(scene.objects) != study["objects"]+1 or cinema.sun_in(scene) != study["winter_sky"]):
        raise ValueError("Only one light below the wire tray may differ")
    _check_camera(scene, study)
    study.update(control="Snow light through the wire deck", original_daylight=before,
                 original_objects=study["objects"], objects=len(scene.objects),
                 daylight=after, tray_return_scale=scale)
    if "window_reflections" in study:
        study["original_reflections"] = study["window_reflections"]
        study["window_reflections"] = cinema.reflected_openings(scene)


def _agx_print(scene, dest, settings, original, *, delta=None):
    """Vary the display look or exposure on the same linear result, never both."""
    image = bpy.data.images["Render Result"]
    view = scene.view_settings
    look, ev = view.look, view.exposure
    names = {None: "AgX.png", -.5: "Minus05.png", -1.: "Minus10.png"}
    path = dest/names[delta]
    if (image.type != "RENDER_RESULT" or view.view_transform != "AgX" or path.exists()
            or look != "AgX - Medium High Contrast" or view.gamma != 1.):
        raise ValueError("Need the original AgX result and a fresh reference path")
    try:
        if delta is None:
            view.look = "None"
            if view.look != "None" or view.exposure != ev:
                raise ValueError("Only remove the extra contrast")
            comparison = dict(name=path.name, look=view.look)
        else:
            view.exposure = ev+delta
            if view.look != look or not isclose(view.exposure, ev+delta, abs_tol=1.e-6):
                raise ValueError("Only lower the photographic exposure")
            comparison = dict(name=path.name, look=look, delta=delta, exposure=view.exposure)
        image.save_render(filepath=str(path), scene=scene)
    finally:
        view.look = look
        view.exposure = ev
    if (not render.complete(path, settings) or view.look != look or view.exposure != ev
            or view.view_transform != "AgX" or view.gamma != 1.):
        raise ValueError("Check the AgX result and restored colour settings")
    comparison["picture"] = render.signature(path)
    if comparison["picture"] == original:
        raise ValueError("Check the two appearance prints")
    return comparison


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", required=True, type=Path)
    parser.add_argument("--input", required=True, type=Path, help="Build-only study directory")
    parser.add_argument("--out", required=True, type=Path, help="New still directory")
    parser.add_argument("--clean-of", type=Path, help="Matching private lettered Tests folder")
    parser.add_argument("--compare-agx", action="store_true",
                        help="Also print the same daylight result without added contrast")
    parser.add_argument("--bracket", action="store_true",
                        help="Also print this daylight result half a stop and one stop lower")
    control = parser.add_mutually_exclusive_group()
    control.add_argument("--plain-barbs", action="store_true",
                         help="Suppress only the extra directional return on dark contour tips")
    control.add_argument("--sun-bearing", type=float,
                         help="Relight one unlettered exterior test around world Z, in degrees")
    control.add_argument("--tray-return", type=float,
                         help="Compare one exterior test with a bounce through the wire floor")
    parser.add_argument("--maps", type=int, default=0, choices=(0, 1024, 2048, 4096, 8192))
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if os.name != "nt" or not bpy.app.background or bpy.data.filepath:
        parser.error("Use a fresh background Windows instance without a project argument")
    home = args.home.resolve(strict=True)
    root = (home/"Film"/"V11").resolve(strict=True)
    if (not root.is_relative_to(home) or not (root/"Library").is_dir()
            or root.is_relative_to(HERE.parent.parent)):
        parser.error("Use the private Windows film root")
    src, dest = (_folder(root, path) for path in (args.input, args.out))
    if dest.exists() or dest.is_relative_to(src):
        parser.error("Choose a fresh output outside the prepared project")
    lettered = _pair_folder(args, root, src, dest) if args.clean_of else None
    start = perf_counter()
    study, blend = _project(home, src)
    if "take" in study:
        parser.error("Develop an ordinary still here. Use expose.py for a reviewed landing take.")
    if dest.is_relative_to(root/"Stills"):
        stage.presentation(study)
    if lettered and (study["words"] is not True or study["kind"] == "capture"
                     or len(study["lettering"]["visible"]) != 1
                     or blend != src/(study["kind"]+".blend")
                     or (src/"study.json").resolve() != src/"study.json"):
        parser.error("Pair only an original build-only study with one visible vocal page")
    scene = _scene(study, blend)
    relight = args.sun_bearing is not None
    tray = args.tray_return is not None
    if args.compare_agx or args.bracket or args.plain_barbs or relight or tray:
        if (lettered or not src.is_relative_to(root/"Tests")
                or not dest.is_relative_to(root/"Tests") or "winter_sky" not in study):
            parser.error("Use unlettered outdoor Tests for the daylight comparison")
        _day_comparison(scene, study, args.plain_barbs)
        if args.bracket and study["exposure"] < -7.:
            parser.error("Keep both darker exposures within the study range")
    if tray:
        _tray_comparison(scene, study, args.tray_return)
    if relight:
        cinema.aim_daylight(scene, args.sun_bearing)
        study["control"] = "Winter light from another direction"
        study["original_sky"] = study["winter_sky"]
        study["winter_sky"] = cinema.sun_in(scene)
        if (study["winter_sky"] == study["original_sky"]
                or study["daylight"] != cinema.openings_in(scene)):
            raise ValueError("Change only the bearing of the sky and its sun")
    study["devices"] = render.optix()
    study["texture_limit"] = args.maps
    study["assembled_in"] = src.relative_to(root).as_posix()
    record = dict(study)
    # Older standalone workflows only need the assembled file. Only a print
    # with the original inputs on hand can become the source of a clean pair.
    if lettered or (study["words"] and dest.is_relative_to(root/"Tests") and _paired_start()
                    and len(study["lettering"]["visible"]) == 1
                    and (home/"Private"/"MapV2"/"words.json").is_file()
                    and (home/"Private"/"OwnerV1"/"Timing.lrc").is_file()):
        record["pair"] = _identity(home, root, src, lettered or dest, study)
    if lettered:
        original = _match(lettered, record)
        keep = _exclude(home, root, scene, study)
    limit(scene, args.maps)
    loaded = round(perf_counter()-start, 3)
    print("Developing", study["kind"], study["frame"], "texture limit", args.maps,
          "after fresh load", loaded, flush=True)
    dest.mkdir(parents=True, exist_ok=False)
    tmp = dest/"developing.png"
    scene.render.filepath = str(tmp)
    start = perf_counter()
    if ("FINISHED" not in bpy.ops.render.render(write_still=True)
            or not render.complete(tmp, study["settings"])):
        raise RuntimeError("The still did not finish")
    elapsed = round(perf_counter()-start, 3)
    if render.signature(blend) != study["project"]:
        raise RuntimeError("The assembly changed during rendering")
    if (relight or tray) and (cinema.sun_in(scene) != study["winter_sky"]
                              or cinema.openings_in(scene) != study["daylight"]):
        raise RuntimeError("The control lighting shifted during rendering")
    if "pair" in record and _identity(home, root, src, lettered or dest, study) != record["pair"]:
        raise RuntimeError("The study inputs changed during rendering")
    if lettered:
        _check_exclusion(keep)
        if _match(lettered, record) != original:
            raise RuntimeError("The lettered exposure changed during rendering")
        record = _clean_receipt(record, original, root, dest)
    if args.plain_barbs:
        # A control cannot supply 001068.png to a desk study.
        photo = dest/"Plain.png"
        record["control"] = "Black feather reflections at zero"
    elif relight:
        photo = dest/"Bearing.png"
    elif tray:
        photo = dest/"Tray.png"
    else:
        photo = dest/f"{study['frame']:06d}.png"
    tmp.rename(photo)
    record.update(fresh_load_s=loaded, render_seconds=elapsed, picture=render.signature(photo))
    if args.compare_agx:
        record["contrast"] = dict(look=scene.view_settings.look,
                                  other=_agx_print(scene, dest, study["settings"], record["picture"]))
    if args.bracket:
        prints = [_agx_print(scene, dest, study["settings"], record["picture"], delta=delta)
                  for delta in (-.5, -1.)]
        if prints[0]["picture"] == prints[1]["picture"] or render.signature(photo) != record["picture"]:
            raise ValueError("Check both darker prints and the unaltered primary")
        _check_camera(scene, study)
        record["bracket"] = prints
    with (dest/"study.json").open("x", encoding="utf-8") as file:
        json.dump(record, file, indent=2, allow_nan=False)
    print("Verified", photo.name, "in", elapsed, "seconds", flush=True)


if __name__ == "__main__":
    run()
