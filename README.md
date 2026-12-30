# Viral Craft Media — Beyond the Door

An original scroll-driven portfolio for prospective clients to discover the editor's craft, watch authorized work and make contact. This is a separate project. Preserve the existing website.

## Current setup

**Phase 1C revision approved. Phase 1D spatial preview under review.** The [roadmap](ROADMAP.md) now treats the room as the interface. The visitor will enter through the walnut door, turn toward numbered work bays and a process board, and approach the live timeline on the laptop. The preview renders a fixed path through static room assets. See [status](PROJECT_STATUS.md) and [asset details](ASSET_MANIFEST.md). FRONTEND_DESIGN.md replaces FRONTEND_RULES.md. No application build exists yet.

## Private Phase 1D walkthrough

Open [Studio.html](review/1D/night/Studio.html) locally. Choose Play tour, scroll either direction, scrub the track or jump between stops. Use Work for three original studies, Light for a draggable lighting comparison and Desk to move the cut. The Index opens all five directly. The left and right keys step one frame. The [silent camera pass](review/1D/night/Path.mp4) omits the interactive overlay and reading pauses.

The single-file review uses a fixed route rendered from the approved GLBs. No internet, server or runtime model loader is needed. Keep the whole review folder private. This is an isolated visual prototype. See [the brief](EDITOR_VIDEO.md) for limitations.

## Approved workstation and studio equipment

[Workstation](review/1C/revision/studio.png) · [Controller](review/1C/revision/console.png) · [Process board](review/1C/revision/board.png) · [Equipment rack](review/1C/revision/kit.png) · [Camera](review/1C/revision/camera.png) · [Desk return](review/1C/revision/return.png) · [Screen check](review/1C/revision/screen.png)

Load [ROOM-06](review/1C/revision/ROOM-06.glb) at identity with ROOM-01R and ROOM-02 through ROOM-05. The [editable file](assets-source/blender/Studio-1C-R.blend) contains only the additions. The original exports are unchanged. Screen slates and lights appear only in review. The optional monitor still comes from the local portrait-free door study at review/1D/pov/clean/27.jpg.

From the project root, use Blender 5.3.1 with local Arial Bold. Preserve hand edits first. Skip the builder for a validation-only run and omit view names after the double dash. Render the UV grid last.

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P scripts/blender/studio_revision.py
& $blender -b --factory-startup --python-exit-code 1 -P scripts/blender/studio_revision_review.py -- studio console board kit camera return screen
```

## Approved revised studio shell

Review the [entry](review/1B/revision/arrival.png), [project wall](review/1B/revision/gallery.png), [process wall](review/1B/revision/process.png), [threshold](review/1B/revision/threshold.png) and [furniture fit](review/1B/revision/fit.png). Only the fit view includes the unchanged workstation. The lights are for inspection. No project artwork, interactive controls or final light bake are included.

The [source](assets-source/blender/ROOM-01R.blend) and [candidate GLB](review/1B/revision/ROOM-01R.glb) are separate from the approved original. Load one shell at a time. Rebuild from the project root using Blender 5.3.1, the packed ROOM-01 source, MAT-01 walnut and local Arial Bold. Preserve hand edits first. Skip the generator to inspect existing outputs. Omit view names to validate without rendering.

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P scripts/blender/room_revision.py
& $blender -b --factory-startup --python-exit-code 1 -P scripts/blender/room_revision_review.py -- fit gallery arrival process threshold
```

## Earlier film study

[The Cut](review/1D/pov/Cut.html) preserves the kinetic type and rolling edit for reference. Its [brief](EDITOR_VIDEO.md) describes the previous film. The new direction gives the visitor control of the viewpoint and ties the work to the room itself.

The following character commands are historical only. Exclude all CHAR files, including local copies under public/models, from future builds. Git ignore rules alone do not prevent a build from copying them.

## Archived Phase 1D character revision

Review the [unrigged replacement](review/1D/revision/) locally. Its [editable source](assets-source/blender/CHAR-01R.blend), [GLB](public/models/CHAR-01R.glb) and review evidence are private and ignored by Git. The earlier rig only fits the original mesh.

Run from the project root. Back up manual work first. To regenerate the mesh without the original archive, use the private first-pass file with its packed portrait. The generator also accepts the verified owner ZIP for a fresh projection. Skip the first Blender command to check an existing GLB.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$portrait = "review/1D/revision/portrait-input.blend"
& $blender -b --factory-startup --python-exit-code 1 -P scripts/blender/portrait.py -- $portrait
& $blender -b --factory-startup --python-exit-code 1 -P scripts/blender/portrait_review.py -- validate front angle profile body back
```

## Archived rig review

Review [breathing](review/1E/Idle.mp4), [typing](review/1E/Typing.mp4) and [head movement](review/1E/HeadTurn.mp4). The [rig](assets-source/blender/CHAR-02.blend), [animated export](public/models/CHAR-02.glb) and [review files](review/1E/) contain the authorized likeness. Keep them private.

From the project root, the first command after the path assignment rebuilds the rig, GLB and timing file from the approved CHAR-01 source. Skip it to inspect existing outputs. Back up hand edits before rebuilding. The review requires ROOM-01 through ROOM-05, their validation records and FFmpeg on PATH for videos.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P scripts/blender/rig.py
& $blender -b --factory-startup --python-exit-code 1 -P scripts/blender/rig_review.py -- validate motion
& $blender -b --factory-startup --python-exit-code 1 -P scripts/blender/rig_review.py -- seat face keys shoulder
```

## Archived standing character review

The [editable character](assets-source/blender/CHAR-01.blend), [runtime export](public/models/CHAR-01.glb) and [renders](review/1D/) contain an authorized personal likeness. Keep these local until release is approved. The GLB has a recognizable baked face texture. No original reference archive is needed to inspect the asset.

Run from the project root. Only rebuild if the private owner ZIP is available and any hand edits are backed up. For a rebuild, set `$archive` to its local path and run `& $blender -b --factory-startup --python-exit-code 1 -P scripts/blender/editor.py -- $archive`. This regenerates the assembly and GLB. For independent validation and rendering use the commands below.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P scripts/blender/editor_review.py -- validate front angle profile body back
```

## Original Phase 1C review

Open the [workstation assembly](assets-source/blender/Studio.blend) or [review renders](review/1C/). Run from the project root. Preserve any hand edits first. The builder regenerates Studio.blend and ROOM-02 through ROOM-05. The review script checks all seven exports together. Omit shot names for checks alone. Keep the screen calibration shot last.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P scripts/blender/studio.py
& $blender -b --factory-startup --python-exit-code 1 -P scripts/blender/studio_review.py -- studio chair laptop headphones screen
```

## Original Phase 1B review

Inspect the [room shell](assets-source/blender/ROOM-01.blend) or [renders](review/1B/). Rebuild from the root with Blender 5.3.1. The builder regenerates ROOM-01 and its maps. The review script verifies the approved entrance hashes, loads all three GLBs at identity and replaces the review outputs. Preserve hand edits first.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P scripts/blender/room.py
& $blender -b --factory-startup --python-exit-code 1 -P scripts/blender/room_review.py -- corner entry return threshold
```

## Phase 1A review

Open the [editable assembly](assets-source/blender/Entrance.blend) in Blender 5.3.1 or inspect [the review renders](review/1A/). Rotate the ENT-01_Hinge parent about Blender Z. The closed pose is zero. Source dimensions and runtime axes are in the [manifest](ASSET_MANIFEST.md).

Reproduce from the root in PowerShell. These commands regenerate the named outputs, so preserve hand edits separately. The texture generator uses Python with NumPy and Pillow.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
python scripts/blender/wood.py
& $blender -b --factory-startup --python-exit-code 1 -P scripts/blender/entrance.py
& $blender -b --factory-startup --python-exit-code 1 -P scripts/blender/review.py -- validate front detail closed reverse ajar
```

## Proposed workflow

1. Approve each Phase 1 batch separately. Keep references local and private. Retain editable sources, record permissions, export runtime files, inspect them independently and stop for review. No proxy, outside upload or purchase without permission.
2. After asset and Phase 2 approval, verify compatible Node/npm and package versions before configuring React, Vite and JavaScript. Document actual install, development, lint, test and production commands when scripts exist. Blender with working background Python is the proposed authoring prerequisite. Use FFmpeg/ffprobe for authorized media.
3. Use Three.js with React Three Fiber and Drei on one persistent canvas. Map native scroll to one normalized progress value, named chapter ranges and seekable GSAP/ScrollTrigger keyframes. One camera controller reads position, target, lens and easing. Keep native scrolling, omit Lenis initially and use CSS for simple feedback.
4. Keep navigation, copy, project details and contact in semantic HTML. Provide direct access, visible keyboard focus, reduced-motion and WebGL failure paths. Target WCAG 2.2 AA. Centralize CSS tokens, use at most two font families and solid colors. Use physical shadows and a narrow light spill without decorative glow, gradients or neon.

## Chapter dependencies

| Phase | Story checkpoint | Requires prior gate and |
|---|---|---|
| 3 | The Door opens and the camera crosses the threshold | Approved entrance, materials, lighting, typography and Phase 2 renderer. Flank the door with “A KID WITH” and “~~DREAMS~~ GOALS.” |
| 4 | First-person approach and lateral room turns | Furnished room and approved POV-02 camera cues |
| 5 | The Cut connects gallery bays, process notes and the laptop | Approved POV-02 cues and verified destinations from 1G |
| 6 | Playback, rolling edit and entry into the screen | ROOM-04, POV-02 edit cues and original UI-01 implementation |
| 7 | Selected Work shows real edits | Approved projects, posters, rights and matched comparisons where available |
| 8 | The Finale offers replay and contact | Approved ending, copy, links and contact details |

## Proposed budgets and evidence

| Measure | Initial target for review |
|---|---|
| Cold entrance | ≤3 MiB transferred through first usable entrance, including ≤500 KiB compressed JS. No room models or portfolio video at startup. |
| Entrance rendering | ≤100 draw calls and ≤150k visible triangles per frame, textures ≤2048 px per side initially |
| Motion | Aim for 60 fps on capable desktops, 95th percentile frame time ≤16.7 ms. Test a simpler 30 fps tier at ≤33.3 ms on integrated graphics. |
| Web vitals | Target 75th percentile LCP ≤2.5 s, INP ≤200 ms and CLS ≤0.1 when field data exists. Report lab checks separately. |

These are proposals, with no measurements yet. Preload the next chapter on approach and release unused resources. Profile cold transfers and repeated traversals, recording device, viewport, network, memory and frame times. Adjust quality after measurement.

At each scene gate capture 0/25/50/75/100% and transition frames. Test reverse, rapid scroll, stops, direct navigation, resize, keyboard, touch, reduced motion and failed loads. Check contrast, clipping, collisions, console errors and layouts from 320 px through desktop in both orientations. Review the design checklist and record actual build, lint and test results.

Phase 9 requires inspecting the production build, verifying rights, metadata, captions, links, fallback and rollback instructions for the approved host. Keep previews private and unindexed. Publishing or replacing the old site requires separate explicit permission.
