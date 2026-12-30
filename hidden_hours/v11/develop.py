"""Develop one build-only still in a fresh Windows process without resaving its scene."""
import argparse
import json
import os
from pathlib import Path
import sys
from time import perf_counter

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import render
from v11 import stage
from v11.contract import STUDIES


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
    code = [*sorted(HERE.glob("*.py")), HERE.parent/"render.py", HERE.parent/"edit.py"]
    if study["words"]:
        code.extend(HERE.parent/name for name in ("check_words.py", "score.py", "type_design.py"))
    if study["code"] != {p.name: render.signature(p) for p in code}:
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
            or len(scene.objects) != study["objects"] or stage.validate(scene, f) != study["maps"]):
        raise ValueError("Saved objects, camera, maps or scene identity changed")
    size = study["settings"]
    if (scene.render.resolution_x != size["width"] or scene.render.resolution_y != size["height"]
            or scene.render.resolution_percentage != 100 or scene.cycles.samples != size["samples"]
            or scene.cycles.device != 'GPU' or scene.render.use_simplify
            or scene.render.use_sequencer or scene.render.image_settings.file_format != 'PNG'):
        raise ValueError("Unexpected settings on the saved still")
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


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", required=True, type=Path)
    parser.add_argument("--input", required=True, type=Path, help="Build-only study directory")
    parser.add_argument("--out", required=True, type=Path, help="New still directory")
    parser.add_argument("--maps", type=int, default=0, choices=(0, 1024, 2048, 4096, 8192))
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if os.name != "nt" or not bpy.app.background or bpy.data.filepath:
        parser.error("Use a fresh background Windows instance without a project argument")
    home = args.home.resolve(strict=True)
    root = (home/"Film"/"V11").resolve(strict=True)
    if not root.is_relative_to(home) or not (root/"Library").is_dir():
        parser.error("Use the private Windows film root")
    src, dest = (_folder(root, path) for path in (args.input, args.out))
    if dest.exists() or dest.is_relative_to(src):
        parser.error("Choose a fresh output outside the prepared project")
    start = perf_counter()
    study, blend = _project(home, src)
    if "take" in study:
        parser.error("Develop an ordinary still here. Use expose.py for a reviewed landing take.")
    scene = _scene(study, blend)
    limit(scene, args.maps)
    study["devices"] = render.optix()
    study["texture_limit"] = args.maps
    study["assembled_in"] = src.relative_to(root).as_posix()
    study["fresh_load_s"] = round(perf_counter()-start, 3)
    print("Developing", study["kind"], study["frame"], "texture limit", args.maps,
          "after fresh load", study["fresh_load_s"], flush=True)
    dest.mkdir(parents=True, exist_ok=False)
    tmp = dest/"developing.png"
    scene.render.filepath = str(tmp)
    start = perf_counter()
    if ("FINISHED" not in bpy.ops.render.render(write_still=True)
            or not render.complete(tmp, study["settings"])):
        raise RuntimeError("The still did not finish")
    study["render_seconds"] = round(perf_counter()-start, 3)
    if render.signature(blend) != study["project"]:
        raise RuntimeError("The assembly changed during rendering")
    photo = dest/f"{study['frame']:06d}.png"
    tmp.rename(photo)
    study["picture"] = render.signature(photo)
    with (dest/"study.json").open("x", encoding="utf-8") as file:
        json.dump(study, file, indent=2)
    print("Verified", photo.name, "in", study["render_seconds"], "seconds", flush=True)


if __name__ == "__main__":
    run()
