# Windows workstation and prototype backup

Verified the clean isolated Science-Fair-Birds checkout on `indy/video/frantisek111` at `62fc3d040dd2aa6ef1d4a6748abbcb781c7ae221`. The Windows Videos known folder resolved to the owner's local Videos directory. All paths below are relative to its **The Hidden Hours** folder. Used indy-team-rules, indy-vault, cinematic-film and verify-and-stop. No render, installation, download or change to a project or preference.

## Workstation

| Check | Result |
|---|---|
| Windows | Windows 11 Home x64, build 26300 |
| CPU and memory | Core i9-12900H, 14 cores, 20 logical processors. 32 GiB installed, 31.7 GiB visible, about 8.2 GiB available |
| Blender | 5.1.2, build ec6e62d40fa9, Cycles enabled |
| NVIDIA | RTX 4060 Laptop GPU, driver 617.14, compute capability 8.9, 8,188 MiB VRAM with 5,499 MiB free at inspection |
| Other graphics | Windows also lists Intel Iris Xe |
| Storage | Local NTFS, 101,314,871,296 bytes free before backup |

Blender enumerated the same single NVIDIA device and CPU option for both CUDA and OptiX. Count the GPU memory once. Free memory and disk are snapshots. A 2,880-picture 3840 × 1608 RGB16 sequence alone would take about 99.4 GiB uncompressed. Measure actual compression and peak memory in the approved small proofs before budgeting a full sequence. No throughput benchmark was run.

## Local assets and formats

Blender registered Append and Link for native files, FBX, glTF, OBJ, PLY, STL, USD, Alembic, volume import, SVG grease pencil and image planes. The build exposes USD, Alembic and OpenVDB. Registration alone does not establish rig, animation or material fidelity.

The single configured custom library directory was missing. The bundled Essentials directory contained 13 blend files in brushes and nodes. Daybreak contained 55 blend files and one FBX. The current project's earlier Proof/V1 and V2 studies used the procedural great tit described in CREDITS.md and tit.py. The separate supplied FBX and textures in Proof/RobinV1/Source are for a robin. The five reusable scenes in each of the V8 and V10 Delivery/Library folders cover the bird, feeder, orchard and two desk setups. These are prototype references only. I found no separate verified Parus major scan or supplied great tit rig in the checked project and asset locations. The inventory was limited to the project, local Blender libraries and Daybreak.

## Private archive

Created `Archive/Before-V11` with the original relative layout. `SHA256.jsonl` records each mode, relative path, byte count and SHA-256. `Source-e2acf11.zip` came from git archive at `e2acf118380dd5fe04b64a2b3885071cccce6623`. Its commit comment and ZIP integrity passed. SHA-256 `5c8bee5499a7fb47207edbb53c07be02c98fdb37ca9e21270a0ee1e1686e194a`. This is a tracked source snapshot without Git history.

- **Independent copies** total 497 files and 7,581,685,423 bytes. Each destination had a separate file identity and matched the input hash. This includes all 178 editable blends under Film and Proof, maps, supplied timing, camera assets, stills, source textures, records, receipts, review stems, the root preview, both V8 and V10 animatics, V8 viewing MP4 and the RobinV2 proof movie.
- **Shared image files** are limited to numbered PNGs used by the timelines. The backup verifies recipe range, numbered filename, RGB depth, dimensions and PNG integrity, hashes the original, then checks that each NTFS hard link has the same file identity. Editing either path in place changes both. Treat the frames as immutable and copy to a new file before retouching.
- **Preserved in place** at `Film/V8/Delivery/Master/The Hidden Hours.mov` is the 8,071,344,666-byte master. Its hash is in the manifest. Earlier tests, unreferenced pilot pictures, loose scratch scripts, caches and external source locations remain in place. The archive is local to the same disk. It protects independent project copies against editing mistakes and cannot protect against disk loss.

## Reopen and recovery checks

The copy, master hash and PNG checks took about 220 seconds. The 8,927 link entries account for 62,017,382,700 bytes of shared data. The volume had 93,757,603,840 bytes free afterwards. The manifest digest is `e5c5fda30603ca37e1565ee847ac9e37d1de83525e07521f15aeb3ee96e65ab6`. No reparse points were used in the backup. `Film/V11` remained absent.

Blender opened all 178 archived projects offline with automatic project scripts disabled. The six sequencer projects resolved all relative picture strips inside the archive. Each packed soundtrack matched a copied WAV by SHA-256, 12 matches in total.

| Archived project group | Images resolved per edit | Source camera references |
|---|---:|---|
| Film/V8/Edit, review and native edits | 2,880 | 17 each |
| Film/V10/Edit, review | 2,880 | 17 |
| Proof/RobinV2/Edit, approach | 287 | 2 |
| Film/V8/Review/Tuning126, two working copies | 2,880 | 17 each using the V8/Edit anchor |

The two tuning copies retained the original human-readable source list. Its paths start from `Film/V8/Edit`, even though the actual strips resolve from the working copies. Both lists were checked against this original anchor.

**Restore cameras at the original depth.** In 145 projects, including the 17 V8 and 17 V10 cameras, relative font paths reach the Windows fonts folder from the original location but miss it two levels deeper in the archive. The files exist at their original targets. Restore the relative tree to a new sibling of the film root at the same depth on this PC, or relink fonts in a separate working copy. Keep the archived blends untouched.

Six earlier files in Film/V1, V3, V4, V5 and Proof/RobinV2 also have 30 unresolved image references at both depths. Blender reports zero users for all 30. These are unused image data blocks. No active picture strip was missing. The checks establish file identity and path resolution, without rendering or certifying the original appearance of every camera.
