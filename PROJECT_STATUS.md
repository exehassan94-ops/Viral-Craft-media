# Project status

**Phase 1E — PAUSED FOR REDESIGN.** Owner approved phases 0 through 1D, including CHAR-01, and authorized only Phase 1E. FRONTEND_DESIGN.md replaces FRONTEND_RULES.md per owner.

## Phase 1E rig and motion review

Created [CHAR-02](assets-source/blender/CHAR-02.blend) and embedded CHAR-03 in the [animated GLB](public/models/CHAR-02.glb). Added scripts/blender/rig.py and rig_review.py, review/1E timing, validation, four stills, three clips and a [12-second reel](review/1E/Preview.mp4). FFmpeg decoded all 288 frames at 24 fps. All nine GLB hashes match their validation records. Updated README.md, ASSET_MANIFEST.md and PROJECT_STATUS.md. Source likeness and approved workstation files remain unchanged. The rigged copy adjusts sleeves, crown coverage, finger roots and trouser fit for sitting.

Ran the [rebuild and review commands](README.md). Blender reimported the GLB at the approved workstation and checked weights, UVs, seated clearance and 291 pose samples. Each loop returns to identical bone matrices. All 15 strikes came within 0.14 mm of key surfaces. No tested hand intersections with desk or laptop across the typing loop. Sampled shirt clearance and floor contact at one-second intervals and checked seated trousers against the chair. Separate triangle check found no degenerate faces or reversed average normals. [Results](review/1E/validation.json).

Review [Idle](review/1E/Idle.mp4), [Typing](review/1E/Typing.mp4) and [HeadTurn](review/1E/HeadTurn.mp4) in Workbench shading. See Cycles views of [seating](review/1E/seat.png), [face](review/1E/face.png), [hands](review/1E/keys.png) and [rear reach](review/1E/shoulder.png). Inspection lighting only, blank screens and duplicate headset hidden. No glow or added interface. The face is static, the keys do not depress and segmented joints can show seams up close. No exhaustive cloth self-collision or browser performance testing.

The owner rejected the current visual style and character model after reviewing Phase 1E. Preserve this checkpoint for comparison. Revisit the character direction with the owner before further modeling or rigging. Keep the likeness local. Phase 1F remains unauthorized.

## Phase 1D visual review

Owner supplied a local ZIP with a front portrait and three-view sheet and authorized likeness use. No external upload or GitHub publication. Removed temporary original image copies. The recognizable texture is embedded in the model. Keep the source, export and renders private. See [manifest](ASSET_MANIFEST.md).

Created scripts/blender/editor.py and editor_review.py, assets-source/blender/CHAR-01.blend, public/models/CHAR-01.glb and review/1D evidence. Updated README.md, ASSET_MANIFEST.md and PROJECT_STATUS.md. Seven earlier GLB hashes match their approved values.

Ran the [Blender commands](README.md) using the local owner archive and the validate front angle profile body back arguments. Fixed strand tip arithmetic, shading normals on tight curls, shirt overlap and portrait projection boundaries. Reimported the GLB in Blender 5.3.1. [Results](review/1D/validation.json) cover triangle area, normal alignment, finite UVs, positions and transforms, floor contact, scale, single embedded portrait map and absence of rigs and clips. Isolated studio lighting, no glow or interface effects. No browser measurements, deformation checks or final scene assembly.

Owner approved the standing character. [Front](review/1D/front.png), [three-quarter](review/1D/angle.png), [side](review/1D/profile.png), [body](review/1D/body.png) and [rear](review/1D/back.png). Height about 1.73 m including hair. Lower body, footwear, hidden features and proportions inferred. Layered stylized curls, static eyes and lips.

## Phase 1C review

Created ROOM-02 through ROOM-05. Owner approved all four on 2026-12-28. Added scripts/blender/studio.py and studio_review.py, assets-source/blender/Studio.blend, four public/models GLBs and five review/1C PNGs plus validation.json. Updated README, ASSET_MANIFEST and PROJECT_STATUS. Verified original instruction hashes and approved GLB hashes. No character or frontend work.

The owner requested online research. Image search returned HTTP 429. Used manufacturer product specifications and the owner's room photo for scale and styling. See [manifest](ASSET_MANIFEST.md) for links and geometry metrics. Proposed single monitor, integrated keyboard, nearfield speakers, mouse and headphones. Solid finishes with oxide accents, no logos, neon or glow. The review lighting, repositioned chair in its detail view and temporary UV chart are excluded from exports.

Ran the [Blender commands](README.md) and repeated validation without shots. Corrected cable normals and a degenerate earcup bevel before the final pass. [Results](review/1C/validation.json) include reimport checks for finite geometry and UVs, winding, clearances and dimensions. Desk and chair clear each other and the paneling. Seat to desk underside is 221.5 mm. Central knee clearance sampled on a 46 × 41.4 cm grid. Two estimated arm paths reach the keyboard without crossing chair or desktop. Recheck actual hands in 1E.

Lid passed 116 opening positions against deck, keys and equipment, excluding hinge hardware and steel vents. All four screen corners remained visible from 51 positions along the proposed seated approach. The earlier camera path stays at least 649 mm from new furniture. These are geometric checks only. No character fit, final lighting, browser performance or timeline implementation claimed.

Review [workstation](review/1C/studio.png), [chair](review/1C/chair.png), [laptop](review/1C/laptop.png), [headphones](review/1C/headphones.png) and [screen orientation](review/1C/screen.png). Phase 1C accepted.

## Phase 1B room shell

One corner image received. Proposed 4.8 × 4.5 × 2.8 m shell with graphite tile, cement panels, a recessed bay and acoustic grid. The entrance wall and walnut landing remain part of ENT-02. Following the design checklist, used red surface trim without neon or glow. Studio lighting is only for inspection. No furniture, character, animation or frontend work.

Created room.py and room_review.py under scripts/blender, ROOM-01.blend, two source maps, ROOM-01.glb and review/1B evidence. Updated README, ASSET_MANIFEST and PROJECT_STATUS. See [commands](README.md) and [file records](ASSET_MANIFEST.md).

- Ran both Blender scripts. Imported all three GLBs together. Verified entrance SHA-256 hashes, dimensions, embedded maps, normals, finite transforms and UVs. Additional Python/NumPy inspection found 7,240 unique triangles and no degenerate UV triangles.
- [Validation](review/1B/validation.json) passed. The first joint check sampled the central 2 mm grout recess. Tested that depth separately and measured the walking surfaces on either side within 0.11 mm of zero. No leaf-to-shell intersection at 91 integer angles from closed through 90°.
- Sampled a proposed camera path every centimetre or less with the door at 85° and 90°. Minimum point clearance 247 mm. Sightline from inside the landing to the proposed desk target remained unobstructed. Recheck after furnishing and before camera choreography. No browser performance or final lens claims.
- [Corner](review/1B/corner.png), [inside entry](review/1B/entry.png), [return](review/1B/return.png) and [door connection](review/1B/threshold.png). Owner approved Phase 1B on 2026-12-28.

## Entrance review

- Created ENT-01, ENT-02 and entrance samples of MAT-01. Owner approved these items on 2026-12-28. See [manifest](ASSET_MANIFEST.md) for provenance and metrics and [README](README.md) for commands. Added editable source and maps in assets-source, four generators and review tools under scripts/blender, two GLBs under public/models and evidence under review/1A. Updated these three documents. Original instructions and roadmap hashes unchanged.
- Ran wood.py, Blender entrance.py and review.py on Blender 5.3.1. An initial upper trim collision was fixed by raising the lintel 12 mm. Corrected the test to drive the imported hinge in XYZ mode and verify its world matrix at each sample.
- [Validation](review/1A/validation.json) passed with embedded maps, UVs, finite transforms, nonzero triangle areas and a separate NumPy check of face winding against vertex normals. 28,400 triangles in 8 primitives, 1,763,624 bytes combined. No moving-to-static intersections at integer degrees 0 through 90. Sampled central path at x=0, z=1.10 m, y=-1.20 to +0.40 m every centimetre at 85–90°. Minimum surface distance 247 mm. This does not validate a future camera frustum or the unbuilt room.
- Isolated Cycles review of reimported exports at [54°](review/1A/front.png), [21°](review/1A/ajar.png), [closed](review/1A/closed.png), [reverse](review/1A/reverse.png) and [hardware detail](review/1A/detail.png). Check inferred scale and repeated rear paneling. The exposed rear edge marks the future floor connection. Studio lights and backdrop excluded from runtime. No bloom, UI, invented copy, browser runtime or room implementation. Final light study deferred to 1F.
- Phase 1A accepted. Preserve the approved exports.

Read AGENTS.md, FRONTEND_DESIGN.md and ROADMAP.md completely. Initial recursive inventory found only these three files. No nested instructions, application, dependencies, reference images, media or production assets. Added README.md, ASSET_MANIFEST.md and PROJECT_STATUS.md only. No installs, Git initialization, modeling, uploads or deployment. Zero assets created or approved. All 17 entries pending, including optional audio.

## Phase 0 local evidence

| Check run | Observation |
|---|---|
| Get-ChildItem -Force -Recurse -Name, Get-Content -Raw | Fresh documentation folder. AGENTS.md names FRONTEND_RULES.md, which is absent. |
| git status --short --branch, git --version | No Git repository. Git 2.56.1.windows.2 available. |
| node --version, npm.cmd --version, python --version | Node v26.15.0, npm 11.21.3, Python 3.12.10 |
| ffmpeg -version, ffprobe -version | Both 9.1 full build |
| Get-Command, Get-Item and uninstall registry lookup, Python importlib.util.find_spec | Blender absent from PATH and checked install locations. No bpy, trimesh or Playwright in the active Python. Background Blender scripting, GLB export and isolated 3D review unverified. |
| Browser executable ProductVersion, Get-CimInstance Win32_VideoController | Chrome 159.0.8154.113, Edge 159.0.4402.78, Intel UHD Graphics driver 32.0.101.7088. CIM succeeded on retry outside sandbox. WebGL and device performance untested. |

Reviewed the proposed visual constraints, authentic content, fallback and motion plan against FRONTEND_DESIGN.md §20. No UI, render, scripts or build exist to test. Package compatibility remains unverified. See [README](README.md) for proposed architecture and budgets and [manifest](ASSET_MANIFEST.md) for review gates.

## Phase 1A setup

Installed via `winget install --id BlenderFoundation.Blender --exact --version 5.3.1 --source winget --silent --accept-source-agreements --accept-package-agreements --disable-interactivity`. Installer hash verified. Fallback ZIP discarded unused.

- `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` with `--version` reported 5.3.1.
- `--background --factory-startup --python-exit-code 1 --python-expr` ran bundled Python 3.13.13. Blender interpreted braces in the sandbox temp path as template syntax. Retried with standard Windows Temp and passed with exit code 0.
- Factory scene only. Cycles CPU rendered a 64×64 PNG with pixel variation. Exported a 1,936-byte GLB and imported into an empty scene. One mesh retained 2 × 2 × 2 dimensions. Temporary directory removal verified. GUI, GPU and browser playback untested.
- Updated README.md, ASSET_MANIFEST.md and PROJECT_STATUS.md. No frontend or production assets created. Design checklist remains applicable at visual review.

The subsequent owner reference and entrance review are recorded above.
