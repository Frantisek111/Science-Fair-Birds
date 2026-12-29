"""Verify and install a private, source-only copy of The Hidden Hours on Windows."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
from tempfile import TemporaryDirectory


ROOT = Path(__file__).absolute().parents[1]
TREES = ("hidden_hours", "film")
EXTENSIONS = {".py", ".tsx", ".cjs", ".md"}
GUIDES = ("README", "EDITING", "CREDITS", "SCORE", "RENDERING", "HANDOFF")
START = """The Hidden Hours

Start with hidden_hours/README.md. See hidden_hours/EDITING.md for camera controls.
Go up two folders from Source to your film version. Open a file in Shots with
Blender and use File > Save As in a new folder before editing. Edit holds the
timeline and Review holds previews. Leave the original images in Assets and
Frames in place.

Read hidden_hours/CREDITS.md before sharing. For timing and new pictures, see
hidden_hours/SCORE.md and hidden_hours/RENDERING.md. Keep the Private folder,
media and original projects on this PC.
"""


def require(condition, message):
    if not condition:
        raise ValueError(message)


def component(name):
    """Forbid traversal, device names, alternate streams and Windows aliases."""
    require(name and name.casefold() != ".git" and not name.endswith((" ", "."))
            and not Path(name).is_reserved()
            and not re.search(r'[\\/:*?"<>|\x00-\x1f]', name), "Unsafe path component")


def mode(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    require(not info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
            and not stat.S_ISLNK(info.st_mode), "Unexpected link or reparse point")
    return info.st_mode


def local(path):
    from ctypes import c_wchar_p, windll

    require(path.is_absolute() and re.fullmatch(r"[a-zA-Z]:", path.drive)
            and windll.kernel32.GetDriveTypeW(c_wchar_p(path.anchor)) == 3,
            "Choose an absolute path on a local fixed drive")
    for part in path.parts[1:]:
        component(part)


def directories(folder, private=False, create=False):
    for path in (*reversed(folder.parents), folder):
        kind = mode(path)
        if create and kind is None:
            path.mkdir()
            kind = mode(path)
        require(kind and stat.S_ISDIR(kind) and path.resolve(strict=True) == path,
                "Expected a normal directory without redirects")
        if private:
            require(mode(path / ".git") is None
                    and not (mode(path / "HEAD") and mode(path / "objects")),
                    "Choose a destination outside all Git projects")


def fresh(out, create=False):
    local(out)
    require(out.name and not out.is_relative_to(ROOT), "Use a fresh private destination")
    directories(out.parent, private=True, create=create)
    require(mode(out) is None, "Destination already exists")


def git(*args):
    # Ignore inherited repository overrides and refuse remote object retrieval.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_ALLOW_PROTOCOL="", GIT_NO_LAZY_FETCH="1",
               GIT_NO_REPLACE_OBJECTS="1", GIT_TERMINAL_PROMPT="0")
    exe = shutil.which("git.exe")
    require(exe, "Use the installed Git for Windows")
    local(Path(exe))
    require(not Path(exe).resolve().is_relative_to(ROOT), "Use Git outside the checkout")
    command = [exe, "-c", "core.fsmonitor=false", "-c", "protocol.allow=never", *args]
    return subprocess.run(command, cwd=ROOT, env=env,
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, check=True).stdout


def clean(revision):
    top = git("rev-parse", "--show-toplevel").decode("utf-8").strip()
    require(Path(top) == ROOT, "Run the tracked script from the project checkout")
    require(git("rev-parse", "--verify", "HEAD").strip() == revision.encode("ascii"),
            "HEAD must match the full approved revision")
    require(not git("status", "--porcelain=v1", "-z", "--untracked-files=all",
                    "--ignore-submodules=none"), "Use a clean checkout")


def blob_id(data, length):
    # Git identifies the blob including its type and decimal byte count.
    h = hashlib.new("sha1" if length == 40 else "sha256", usedforsecurity=False)
    h.update(b"blob %d\0" % len(data))
    h.update(data)
    return h.hexdigest()


def source(name, oid):
    parts = name.split("/")
    require(parts[0] in TREES and len(parts) > 1, "Unexpected source path")
    path = ROOT
    for index, part in enumerate(parts):
        component(part)
        require(not part.startswith(".") and not re.search(
            r"(?i)(?:^|[._-])(?:private|secrets?|credentials?|passwords?|tokens?|logs?|lrc)"
            r"(?:[._-]|$)",
            part), "Private source name")
        path /= part
        kind = mode(path)
        expected = stat.S_ISREG if index == len(parts)-1 else stat.S_ISDIR
        require(kind and expected(kind), "Missing or irregular source")
    data = path.read_bytes()
    require(blob_id(data, len(oid)) == oid or
            blob_id(data.replace(b"\r\n", b"\n"), len(oid)) == oid,
            "Working bytes differ from the selected source")
    # These are additional guards for the reviewed text, never a media search.
    text = data.decode("utf-8-sig")
    require("\0" not in text and not re.search(
        r"(?im)[a-z]:[\\/]+users[\\/]|/(?:home|Users)/|-----BEGIN [A-Z ]*PRIVATE KEY-----"
        r"|^\s*\[\d{1,3}:\d\d[.:]\d\d|data:(?:image|audio|video)/"
        r"|://[^/:\s]+:[^/\s]+@"
        r"|\b(?:api[_-]?key|password|passwd|secret|access[_-]?token)\b"
        r"""['"]?\s*[:=]\s*['"][^'"]+['"]""",
        text), "Unexpected private or non-source content")
    return data


def snapshot(revision):
    clean(revision)
    files = {}
    seen = set()
    listing = git("ls-tree", "-r", "-z", "--full-tree", revision, "--", *TREES)
    for row in listing.rstrip(b"\0").split(b"\0"):
        entry, raw = row.split(b"\t", 1)
        permissions, kind, oid = entry.decode("ascii").split()
        require(permissions in ("100644", "100755") and kind == "blob",
                "Unexpected Git link or special entry")
        name = raw.decode("utf-8")
        if Path(name).suffix.lower() not in EXTENSIONS:
            continue
        require(name.casefold() not in seen, "Windows source name collision")
        seen.add(name.casefold())
        files[name] = source(name, oid)
    required = {"hidden_hours/handoff.py", "film/world.py",
                *(f"hidden_hours/{guide}.md" for guide in GUIDES)}
    require(required <= files.keys(), "Incomplete Hidden Hours checkout")
    return files


def verify(folder, hashes):
    """Check all staged names and bytes without following directory links."""
    pending = [folder]
    actual = {}
    while pending:
        directory = pending.pop()
        require(stat.S_ISDIR(mode(directory) or 0), "Unexpected staged directory")
        for path in directory.iterdir():
            kind = mode(path)
            name = path.relative_to(folder).as_posix()
            if kind and stat.S_ISDIR(kind):
                require(any(key.startswith(name + "/") for key in hashes),
                        "Unexpected staged directory")
                pending.append(path)
            else:
                require(kind and stat.S_ISREG(kind) and name in hashes, "Unexpected staged file")
                actual[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    require(actual == hashes, "Staged name or checksum mismatch")


def run():
    require(os.name == "nt", "Use the private Windows checkout")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--revision", required=True, help="Full approved Git commit ID")
    parser.add_argument("--out", type=Path, required=True, help="New private Source directory")
    args = parser.parse_args()
    revision = args.revision.lower()
    require(re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", revision),
            "Supply the full hexadecimal commit ID")
    local(ROOT)
    directories(ROOT)
    require(mode(ROOT / ".git"), "Expected the project checkout")
    tracked = snapshot(revision)
    files = {**tracked, "Start here.txt": START.replace("\n", "\r\n").encode("utf-8")}
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}
    lines = [f"# Git revision {revision}", *(f"{hashes[k]} *{k}" for k in sorted(hashes))]
    files["SHA256SUMS.txt"] = ("\r\n".join(lines) + "\r\n").encode("utf-8")
    hashes["SHA256SUMS.txt"] = hashlib.sha256(files["SHA256SUMS.txt"]).hexdigest()

    fresh(args.out, create=True)
    with TemporaryDirectory(dir=args.out.parent) as temp:
        stage = Path(temp) / "Source"
        stage.mkdir()
        for parent in {(stage / name).parent for name in files}:
            directories(parent, private=True, create=True)
        for name, data in files.items():
            target = stage / name
            with target.open("xb") as stream:
                stream.write(data)
        require(snapshot(revision) == tracked, "Source changed while staging")
        verify(stage, hashes)
        fresh(args.out)
        stage.rename(args.out)  # On Windows this refuses even a late collision.
    print(f"Verified {len(tracked)} tracked files at {revision} plus the guide and checksums.")


if __name__ == "__main__":
    try:
        run()
    except ValueError as exc:
        raise SystemExit(str(exc)) from None
    except (OSError, subprocess.CalledProcessError):
        raise SystemExit("Handoff stopped. Check local Git and private folder access.") from None
