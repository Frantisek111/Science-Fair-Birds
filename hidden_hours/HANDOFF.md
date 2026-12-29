# Keep a private copy of the source

Open **Delivery → Source → Start here.txt** in the selected version of *The Hidden Hours*. The current film lives in [hidden_hours](README.md). The [film](../film/README.md) folder supplies earlier studies and shared Blender helpers. Keep both folders together.

To adjust a camera, go back to the version folder and open the matching project in **Shots**. Use **File → Save As** in a new folder before editing. The sequencer in **Edit** still reads the original pictures. Leave **Assets** and **Frames** in place. See the [editing guide](EDITING.md) and [credits](CREDITS.md).

## Make the copy on the production PC

Use the approved, clean Windows checkout. Set `$root` to the absolute path of the selected private film version and `$approved` to the full commit ID supplied for this handoff. Compare the ID with the checkout before continuing. Use the existing Git for Windows and Python 3.11 in PowerShell from the project root.

```powershell
git.exe rev-parse --verify HEAD
$out = Join-Path $root 'Delivery\Source'
py -3.11 -I -B hidden_hours\handoff.py --revision $approved --out $out
if ($LASTEXITCODE) {throw 'Inspect the checkout and choose an unused private destination'}
```

[handoff.py](handoff.py) reads tracked `.py`, `.tsx`, `.cjs` and `.md` files below the two source folders. It checks the working bytes against the approved Git objects, allowing Windows line endings. Only reviewed text belongs in that revision. Private inputs, recordings, timed words, models, images, project files and logs stay out of the copy. Some earlier study pages refer to pictures that remain in their original folders.

The two generated files are **Start here.txt** and **SHA256SUMS.txt**. The first line of the checksums gives the revision. The remaining lines list the SHA-256 of every source file and the start guide, followed by an asterisk and the relative path. The copier reopens the staged files, checks every name and hash, then renames the verified folder into place. It refuses an existing destination, links, redirected folders, network drives and paths inside a Git project. Keep the approved copy untouched and use a fresh version for changes.

## Check the handoff

Compare the relative paths with the four allowed extensions in `git.exe ls-tree -r --name-only $approved -- hidden_hours film`. Recheck the delivered bytes against the original Windows files and the checksum list. For example, these two values should match the entry for `hidden_hours/README.md`.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'hidden_hours\README.md'
Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $out 'hidden_hours\README.md')
```

In an isolated check, try a mismatched revision, an already populated output and a path in a checkout. Each must stop without installing anything or changing the first copy. Preserve the private media and earlier versions throughout.
