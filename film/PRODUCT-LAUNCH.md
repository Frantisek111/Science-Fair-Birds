# Local Daybreak screening setup

The [EveryInc starter](https://github.com/EveryInc/product-launch-video/tree/68660ae0cbbeb2b942addff4c9b2ca6bbefc5721) supplies the preview tools. The [storyboard](STORYBOARD.md) and Blender projects supply the shots. Use the starter to check Studio before opening the [comparison view](remotion/README.md).

## Install in a separate folder

Verified on Windows 11 Home with Node 26.13.0 and npm 11.21.2. The version 3 lockfile installed `@remotion/cli` and `remotion` at 4.0.450 and TypeScript at 5.9.3. The application requires Node 18 or later. The install left the tracked starter files unchanged. The skill copy matched the source by SHA-256.

npm reported 18 vulnerabilities in the pinned dependency tree (4 moderate, 13 high, 1 critical), deprecated source-map beta packages and a warning about the esbuild postinstall script. No audit fixes, global installs or security setting changes were applied. Keep this review tool local and stop it after use. Review dependency updates separately before reusing this setup for deployment.

Start PowerShell at the film repository root with Git and Node 18 or later. Choose an unused destination outside the checkout. The commands stop if the folder exists or the repository revision differs.

```powershell
$source = (Resolve-Path film/remotion).Path
$clone = Join-Path $HOME 'Tools/product-launch-video'
$revision = '68660ae0cbbeb2b942addff4c9b2ca6bbefc5721'
if (Test-Path -LiteralPath $clone) { throw 'Choose an unused directory' }
git clone https://github.com/EveryInc/product-launch-video.git $clone
if ($LASTEXITCODE) { throw 'Clone failed' }
Set-Location -LiteralPath $clone -ErrorAction Stop
if ((git rev-parse HEAD) -ne $revision) { throw 'Review the new revision first' }
node --version
npm.cmd --version
npm.cmd install
if ($LASTEXITCODE) { throw 'Installation failed' }
npm.cmd ls @remotion/cli remotion --depth=0
```

For Codex, copy the original skill only if the destination does not exist. Keep the starter and its lockfile in the tools directory.

```powershell
$skill = Join-Path $HOME '.codex/skills/product-launch-video'
if (-not (Test-Path -LiteralPath $skill)) {
    New-Item -ItemType Directory -Path $skill -ErrorAction Stop
    Copy-Item -LiteralPath .claude/skills/product-launch-video/SKILL.md -Destination $skill
}
```

## Inspect Studio

The preload pins the renderer host and disables Webpack lazy compilation for this Node process. Without the second step, Webpack opened an additional IPv6 wildcard listener on an automatically selected port during the first Windows check. The fixed starter and Daybreak processes each had exactly one listener at `127.0.0.1:3000`. Both closed after Ctrl+C.

The original starter played in local Chrome. The separate entry passed `tsc --noEmit` and played the real `A-Impact` movie through frame 122 with six files available. The embedded Indy browser loaded Studio but reported failed media requests. Use Chrome on the same PC if that happens. The four-way view still needs both Capture files.

Run the local CLI with the repository's loopback preload. In a second PowerShell window check every listener owned by the Studio process. Stop with Ctrl+C if any listener uses an address other than `127.0.0.1`. The console may print a network address even when the process only listens locally.

```powershell
node --require (Join-Path $source 'loopback.cjs') node_modules/@remotion/cli/remotion-cli.js studio src/index.ts --ipv4 --no-open --disable-git-source
```

```powershell
$port = [int](Read-Host 'Studio port')
$studioProcess = (Get-NetTCPConnection -State Listen -LocalPort $port -LocalAddress 127.0.0.1 -ErrorAction Stop).OwningProcess
Get-NetTCPConnection -State Listen -OwningProcess $studioProcess | Select-Object LocalAddress,LocalPort,OwningProcess
```

Open the loopback address, select **LaunchVideo** and scrub beyond the first second to see the starter fade in. Stop Studio before switching entries. Keep `src/index.ts` intact.

```powershell
if (-not (Test-Path -LiteralPath src/Daybreak.tsx)) {
    Copy-Item -LiteralPath (Join-Path $source 'Daybreak.tsx') -Destination src/Daybreak.tsx
}
node node_modules/typescript/bin/tsc --noEmit
```

Use the [screening instructions](remotion/README.md) to start the Daybreak entry with a separate media folder. Keep the recording, captions and Blender projects outside that folder. With only A–C available, open an individual composition such as `A-Impact`. Wait for both D files before comparing all four edits. At offset 56 compare the first three landings with the Capture glint. The Capture bird lands at 84. Check eye position at 95–96 in Matchcut, phone release at 162 and pen contact through 221. Record notes by cut, orientation and offset. Stop Studio after inspection.
