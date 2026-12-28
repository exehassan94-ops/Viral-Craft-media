# VIRAL CRAFT Media — Beyond the Door
## Interactive cinematic editor portfolio | Development roadmap and execution contract

**Project type:** A completely new, original, scroll-driven 3D portfolio. Do not redesign or overwrite the existing Viral Craft Media website.

**Current authorization:** Phase 0 only. All later phases and asset-production steps require explicit approval from the project owner.

**Initial asset state:** Reference images will be supplied by the owner. No finished 3D models, rigs, environments or other production assets are assumed to exist.

---

## 1. Mandatory instructions for Codex

Before doing any work:

1. Locate and fully read `AGENTS.md` and `FRONTEND_DESIGN.md` in the project, including applicable nested instruction files and any files they reference.
2. Aggressively follow all applicable project instructions. Do not alter, dilute, delete or bypass those files.
3. Inspect existing files, Git status, tooling, dependencies and reference media. Do not overwrite unrelated work.
4. If a requirement conflicts with another instruction, is ambiguous, or cannot be met with the available tools, report the issue and ask the owner. Do not silently substitute a different visual concept.
5. Read this entire roadmap. Use it as the execution plan, subject to the project's applicable instructions and subsequent owner approvals.

### Non-negotiable execution contract

- Implement only the currently authorized phase and approved substep. Never implement the entire roadmap in one pass.
- Every phase has a mandatory approval gate. Stop at the gate; only the owner may authorize the next phase.
- During asset production, obtain approval of each major asset or asset batch before incorporating it into a finished scene.
- Do not build the final scenes until the requisite assets have passed review.
- Do not pretend a reference image, still render, box-model proxy or unrigged mesh is a finished animated 3D asset.
- Temporary proxies are permitted in isolated technical previews only when clearly labeled and approved; do not ship them.
- Do not submit, deploy, publish, replace the old portfolio, upload reference images to third parties, or purchase assets without authorization.
- Do not invent client work, testimonials, results, identities, credentials, media permissions or business contact details.
- Keep progress commentary concise. Report meaningful findings, changes, tests and blockers rather than narrating every operation.
- Maintain a working build and preserve previously approved work. Avoid speculative features and unnecessary dependencies.
- No exact reproduction of proprietary editing software UI. Build an original, professional editing workspace with equivalent storytelling functionality.

### Required progress report at every gate

```text
Phase / step:
Completed:
Files created or changed:
Assets created / approved / pending:
Validation and evidence:
Known limitations or blockers:
Decision needed from owner:
Proposed next step:
Status: AWAITING APPROVAL
```

Update `PROJECT_STATUS.md` before stopping. Never interpret silence as approval. If implementation or validation fails, state the actual result, resolve within the authorized scope if possible, and do not mark the phase complete prematurely.

---

## 2. Creative brief

Create an experience that feels like an interactive cinematic short film, not a conventional agency landing page. The visitor controls the progression by scrolling through a young editor's personal creative journey.

### Narrative

| Chapter | Experience | Signature interaction |
|---|---|---|
| 1. The Door | In darkness, a slightly open door emits a narrow shaft of light. Floating typography flanks the doorway. | Scroll opens the door and flies the camera through it. |
| 2. The Room | A young editor sits at a desk working on a laptop in a personal, atmospheric room. | The camera explores the room in a choreographed first-person movement. |
| 3. The Editor | The camera moves beside the character, revealing his face and subtle natural movements. | Controlled camera orbit and close-up reveal. |
| 4. The Timeline | The camera approaches the laptop screen, displaying an original editing workspace. | Timeline scrubbing, preview changes, animated layers and a transition into the display. |
| 5. Selected Work | Actual video-editing projects emerge in an immersive media environment. | Scroll-driven gallery, project previews and editing breakdowns. |
| 6. The Finale | The story resolves visually and introduces contact and consultation options. | A cinematic ending with replay and usable navigation. |

### Approved opening concept

The initial copy is:

**A KID WITH**  
**~~DREAMS~~ GOALS.**

Use the crossed-out word as an intentional visual narrative device. At the opening, place the typography on opposite sides of the slightly open door, with composition appropriate to the viewport. The door is the focal point. As scrolling begins, typography separates or fades, the hinged door opens, light increases and the camera advances across the threshold. Motion must reverse cleanly when the user scrolls backwards.

The laptop, the seated editor, the face reveal and the interactive editing timeline are essential story beats. Detailed room styling, character likeness, other narrative copy, finale treatment and the precise sequence of portfolio moments require owner approval.

### Art direction

- Follow `FRONTEND_DESIGN.md`; the following are creative goals rather than replacements for that document.
- Use a cinematic, high-contrast, carefully lit environment with convincing depth and texture.
- Establish a consistent palette, typography system, surface materials and atmospheric mood.
- Avoid generic SaaS card layouts, excessive neon gradients, gratuitous glassmorphism, decorative badges and filler content.
- Use purposeful motion: every animation supports narrative, spatial continuity or interaction.
- Keep text legible over 3D backgrounds, and keep important controls accessible as real interface elements.
- Use only owner-provided, original, or appropriately licensed media and assets.

---

## 3. Proposed technical architecture

Confirm actual compatibility with the project instructions and installed tools during Phase 0; these are preferences, not authorization to install everything.

| Layer | Preferred solution |
|---|---|
| Application | React, Vite, JavaScript |
| Rendering | Three.js, React Three Fiber, Drei |
| Motion | GSAP, ScrollTrigger; Lenis if compatible and justified |
| Asset creation | Blender and Blender Python, or another approved available tool |
| Asset format | Editable source files; optimized GLB/glTF for runtime |
| Media | Optimized video, poster and texture files; FFmpeg for permitted conversions |
| Effects | Lightweight shaders and post-processing only where necessary |
| Styling | CSS variables and reusable components, consistent with design instructions |
| Validation | Build, lint and tests as supported; browser inspection, asset checks and measured performance |

### Runtime principles

- Prefer one persistent rendering canvas and a coherent camera controller where practical. Isolate scene content into named, testable modules.
- Use one authoritative normalized progress value (0–1) and named chapter ranges or equivalent configuration. Treat story choreography as data rather than duplicated event handlers.
- Use deterministic progress-to-animation mappings or controlled seekable timelines. Forward, reverse and rapid scrolling must produce consistent states.
- Store camera position, target, lens/FOV, easing and object keyframes in configurable scene definitions. Use interpolated paths and collision checks during development.
- Synchronize scroll smoothing, frame updates and scroll-trigger refreshes; avoid multiple competing animation loops.
- Keep 3D presentation separate from semantic DOM navigation, copy, contact links and project details. Do not require WebGL for access to essential information.
- Load subsequent chapters ahead of need, prioritize entrance resources and dispose of unneeded textures, geometry, media and animation listeners.
- Provide reduced-motion and WebGL-unavailable modes, plus responsive camera compositions or simplified scenes.
- Use source assets and optimized runtime exports separately. Do not expose editable source assets unnecessarily in the public build.

### Illustrative directory layout

Adapt this proposal to project instructions and actual needs; do not create empty directories merely to match the tree.

```text
viral-craft-portfolio/
├── AGENTS.md
├── FRONTEND_DESIGN.md
├── ROADMAP.md
├── README.md
├── ASSET_MANIFEST.md
├── PROJECT_STATUS.md
├── assets-source/
│   ├── references/
│   ├── blender/
│   └── textures/
├── scripts/
│   ├── blender/
│   ├── optimization/
│   └── validation/
├── public/
│   ├── models/
│   ├── textures/
│   ├── environments/
│   ├── images/
│   ├── videos/
│   └── fonts/
└── src/
    ├── components/
    ├── scenes/
    │   ├── Entrance/
    │   ├── EditorRoom/
    │   ├── EditorReveal/
    │   ├── LaptopTimeline/
    │   ├── Portfolio/
    │   └── Finale/
    ├── animations/
    ├── cameras/
    ├── shaders/
    ├── hooks/
    ├── config/
    ├── utils/
    └── styles/
```

---

## 4. Asset-first production plan

### Reference collection

Ask the owner for only the missing inputs needed for the approved asset batch. Do not require all media before Phase 0 planning.

| Reference | Desired input |
|---|---|
| Editor likeness | Clear front, side and three-quarter face photos under comparable lighting; full-body pose and clothing reference if available; confirm permission to use the person's likeness. |
| Door | Exterior and interior views or a clear style reference; desired material, frame, hinge side, handle and opening direction. |
| Room | Room layout, mood reference, camera-angle references, wall/floor finishes and desired props. |
| Laptop/workspace | Laptop reference and creative editing UI requirements; reference footage only if authorized. |
| Portfolio | Original or authorized project videos, thumbnails, project names, descriptions, media permissions and relevant verified results. |
| Brand/contact | Approved identity assets, contact details, copy and authorized social links. |
| Environment audio (optional) | Owner-provided or appropriately licensed ambience and sound effects, or approval to create original sound. Keep audio optional and user-controlled. |

Photographs are visual references, not guaranteed complete 3D geometry. Assess available creation tools first. A production-quality rigged likeness may require additional photos, specialist modeling or an approved external asset-production workflow. Never promise a photorealistic character merely because images have been supplied.

### Required asset inventory

All entries initially carry status **NEEDS ASSESSMENT**. Codex must determine dependencies, availability, feasibility and priorities in Phase 0.

| Asset ID | Asset | Required preparation | Scene |
|---|---|---|---|
| ENT-01 | Door and frame | Realistic proportions; separate door leaf and frame; correct hinge pivot, named meshes, UVs, materials | Entrance |
| ENT-02 | Entry environment | Corridor/threshold geometry, surfaces, camera clearance and controlled light gap | Entrance |
| ENT-03 | Light and atmospheric setup | Lighting design, shadows, optional bounded particle or volumetric effect | Entrance |
| ROOM-01 | Room shell | Floor, walls, ceiling, usable entry geometry and unobstructed camera paths | Room |
| ROOM-02 | Desk | Correct proportions, materials, placement and laptop clearance | Room |
| ROOM-03 | Chair | Character-compatible height, seated-body placement and materials | Room |
| ROOM-04 | Laptop | Hinged parts where needed; separate screen mesh, correct UV mapping and display orientation | Room/Timeline |
| ROOM-05 | Equipment and props | Headphones, camera equipment, cables or owner-approved details; optimized geometry | Room |
| CHAR-01 | Editor character | Original/authorized likeness, body, face, hair, clothing and suitable topology | Room/Reveal |
| CHAR-02 | Character rig | Skeleton, skinned meshes, validated joint deformation and seated pose | Room/Reveal |
| CHAR-03 | Character animation | Loopable idle/breathing and typing; subtle head movement where appropriate | Room/Reveal |
| MAT-01 | Material library | UVs, PBR maps, texture color spaces, consistent roughness and surface detail | All 3D scenes |
| UI-01 | Original editor display | Renderable multitrack timeline, preview, playhead and selected controls | Timeline |
| MEDIA-01 | Portfolio media | Owner-supplied footage, permissions, optimized videos and poster frames | Portfolio |
| MEDIA-02 | Portfolio breakdowns | Authorized matched before/after assets, labels and real project descriptions | Portfolio |
| BRAND-01 | Identity and copy | Approved brand files, fonts, headings and contact details | All |
| AUDIO-01 | Optional sound assets | Original or licensed ambience and effects; opt-in playback | All |

### Asset specification and quality gates

- Establish units, axes, coordinate conventions and export settings. Use consistent real-world scale.
- Name objects, materials, joints, animation clips and export files consistently.
- Keep source models, textures and creation scripts editable.
- Position transforms and pivot points correctly. The door's hinge must support natural rotation without clipping the frame.
- Verify room, doorway and furniture dimensions against the intended character and camera.
- Use suitable topology and UVs. Distinguish base color, normal, roughness, metallic and other necessary maps with correct color spaces.
- Rig the character for a believable seated pose; verify joint deformation, hands, keyboard reach and clothing intersections.
- Validate loopable animation, clip duration, pose continuity and compatibility with exported runtime formats.
- Optimize assets based on visual importance and measured runtime cost, not arbitrary polygon reduction.
- Export GLB/glTF and record model size, texture sizes, mesh/triangle counts, material count and animation names where applicable.
- Check for missing textures, corrupt exports, inverted normals, unintended z-fighting, non-finite transforms and scale errors.
- Open exports in an isolated 3D preview or viewer, inspect from multiple angles, test animation playback and capture review evidence.
- Record approval status and provenance in `ASSET_MANIFEST.md`. Wait for owner approval before moving to the next major batch.

---

## 5. Ordered implementation phases

### Phase 0 — Assessment and planning (AUTHORIZED FIRST)

**Objective:** Establish the facts, technical plan and asset-production workflow without building the application.

Steps:
1. Read all applicable instructions and existing documentation.
2. Inventory the directory, existing code, Git status, reference images and media. Identify whether this is a fresh project.
3. Check tool availability and versions where feasible: Node/npm, Blender (including whether headless scripting is available), Python, FFmpeg, Git and browser/rendering facilities. Do not install software unprompted.
4. Identify missing inputs and tooling. Explain any limitation that prevents modeling or previewing assets.
5. Confirm a proposed architecture, narrative milestones, scene dependencies and asset batches.
6. Populate the asset manifest. Establish initial performance budgets and review method as proposals for owner approval.
7. Prepare/update `README.md`, `ASSET_MANIFEST.md` and `PROJECT_STATUS.md` as appropriate. Preserve this roadmap and the project instruction files.
8. Present the proposed Phase 1 workflow and request the first reference image batch.

**Acceptance criteria:** Requirements read and reflected; actual inventory and tool availability recorded; asset list, dependencies and risks documented; proposed implementation and validation strategy ready; no completed frontend, model production or later-phase implementation started.

**Gate:** STOP. Ask for Phase 1 approval and any essential references or tool decisions.

### Phase 1 — Asset production and approval

**Entry:** Phase 0 approved. Relevant references and tools available, or owner approves an alternative workflow.

Execute substeps separately:
- 1A. Review entrance references; produce and validate the door, doorway, entry geometry and proposed material palette.
- 1B. Build the room shell and camera-clearance layout; validate doorway connection and room proportions.
- 1C. Model desk, chair, laptop and essential props; validate character seating scale and screen UVs.
- 1D. Produce the original/authorized editor likeness, topology, hair and clothing; obtain visual approval before rigging.
- 1E. Rig the character and create seated idle, typing and subtle head-motion clips. Validate looping, deformation and hand placement.
- 1F. Prepare materials, light studies, runtime exports, poster textures and an isolated asset-preview workflow. Optimize approved models and run export integrity checks.
- 1G. Inventory portfolio media. Prepare authorized assets when supplied; mark unavailable assets explicitly and request them before their required implementation.

**For each substep:** Create editable sources and runtime exports, inspect/measure results, provide review evidence, update manifest, then STOP for approval of that batch. Do not start the next batch automatically.

**Acceptance criteria:** All assets required for the first integrated scenes are approved, valid, appropriately scaled and ready for runtime use. Later media requirements are tracked, not fabricated. A technically inadequate character or export blocks its dependent scene.

**Gate:** STOP. Ask for Phase 2 approval.

### Phase 2 — Application foundation and preview engine

**Entry:** Approved foundational assets and stack.

Steps:
1. Initialize or minimally configure the approved React/Vite project.
2. Establish CSS design tokens, semantic page shell, responsive canvas and application configuration.
3. Configure Three.js scene loading, camera controller, lighting defaults and asset loaders.
4. Implement centralized scroll progress, deterministic animation helpers and development diagnostics.
5. Establish asset preloading, progress and error states, context-failure handling and accessible non-WebGL fallback.
6. Build an isolated scene preview with approved assets; do not build the full narrative yet.
7. Add appropriate build, lint and test commands and run them.

**Acceptance criteria:** Build succeeds; approved models load without errors; forward/reverse progress works in a minimal test; canvas resizes correctly; assets and listeners are disposed safely; fallback exposes meaningful content.

**Gate:** STOP. Ask for Phase 3 approval.

### Phase 3 — Scene 1: The Door

**Entry:** Approved entrance assets and functional rendering foundation.

Steps:
1. Compose a dark entrance with centered slightly open door and a narrow light spill.
2. Place approved typography on the left and right; use semantic text with appropriate crossed-out styling.
3. Register hinge rotation, text reveal/separation, light evolution and camera dolly against named scroll keyframes.
4. Choreograph the camera from the initial position to the threshold and into the room connection, without wall or door clipping.
5. Add gentle atmospheric motion only where it improves the composition.
6. Tune pacing, easing, contrasts, keyboard/scroll behavior and responsive framing.
7. Validate initial, midpoint, threshold, final and reverse positions; test fast scroll and resize.

**Acceptance criteria:** Opening accurately represents the owner's concept; door opens around the hinge; typography remains legible; camera crosses the opening naturally; no abrupt jump, clipping, stale state or broken animation on reverse scrolling.

**Gate:** STOP. Present entrance preview and obtain approval before Phase 4.

### Phase 4 — Scene 2: The Editor's Room

**Entry:** Approved entrance and room/character assets.

Steps:
1. Connect the room to the doorway with a consistent spatial layout.
2. Assemble approved desk, chair, laptop and props.
3. Position the character in the approved seated pose and integrate approved idle/typing loops.
4. Configure laptop emissive/area-light approximation, environmental lighting and shadows for convincing depth.
5. Choreograph the first reveal of the room and establish the camera route towards the editor.
6. Tune materials, motion, scale, sound-off behavior and rendering cost.
7. Inspect the scene from the doorway, editor-facing angle and several camera checkpoints.

**Acceptance criteria:** Environment matches approved direction; character appears naturally seated and working; laptop and hands align believably; lighting supports readability; no obvious collisions or missing assets; entrance transition remains intact.

**Gate:** STOP. Obtain approval of the room preview.

### Phase 5 — Scene 3: Character reveal

**Entry:** Approved room and character.

Steps:
1. Refine camera target, FOV and controlled orbit from the room reveal toward the editor.
2. Frame the character's face with a believable cinematic angle and natural lighting.
3. Synchronize subtle idle/head movement without implying unapproved dialogue or lip-sync.
4. Blend the orbit toward the laptop approach; avoid passing through the chair, desk or character.
5. Tune motion to minimize disorientation, including a simplified responsive/reduced-motion composition.
6. Inspect stop, reverse and fast-scroll states as well as all intermediate camera keyframes.

**Acceptance criteria:** Face reveal is clear and consistent with approved reference; movement feels choreographed; no geometry intersection, distracting animation loop or abrupt change of camera orientation.

**Gate:** STOP. Obtain approval of character reveal before timeline implementation.

### Phase 6 — Scene 4: Enter the editing timeline

**Entry:** Approved camera motion and laptop screen mesh.

Steps:
1. Design an original video-editing display with recognizable functional concepts: preview, timeline, video/audio tracks, clips, playhead and optional grading controls.
2. Create reusable screen content and map it correctly onto the laptop screen. Select a suitable texture/overlay technique after testing legibility and performance.
3. Bind playhead and preview progression to the story timeline. Use user-authorized media or original test media.
4. Animate clip and track changes; provide an accessible DOM alternative where interaction is essential.
5. Choreograph the camera approaching the screen and crossing into a digital portfolio space using a seamless scale, mask or matched transition.
6. Validate frame synchronization, loading, media fallback, scrolling backwards and camera continuity.

**Acceptance criteria:** Display is original, clearly readable at intended distance and accurately mapped; timeline visibly responds to scroll; transitions do not expose clipping, black flashes, stretched textures or inconsistent playhead state.

**Gate:** STOP. Obtain timeline approval before building the project gallery.

### Phase 7 — Scene 5: Selected work

**Entry:** Approved timeline and owner-provided portfolio assets with permission.

Steps:
1. Confirm project inventory, categories, descriptions, genuine results and media rights; never invent work.
2. Optimize media and generate appropriate posters from supplied footage.
3. Design the immersive gallery: floating frames, scroll-driven depth or pinned horizontal sequence as suited to the approved narrative.
4. Add real project details and accessible preview/open/close controls. Ensure only the intended video plays; pause off-screen media.
5. Add approved editing breakdowns, using matched before/after assets where available. Implement keyboard-accessible comparison controls.
6. Add direct project navigation and a non-3D gallery fallback.
7. Test loading, media errors, interaction, back navigation, slow network and responsive behavior.

**Acceptance criteria:** Actual approved work leads the presentation; media is usable without autoplay audio; navigation and playback controls function; owner can distinguish every project; gallery is visually cohesive and keyboard-accessible.

**Gate:** STOP. Obtain portfolio approval.

### Phase 8 — Scene 6: Finale and contact

**Entry:** Approved chapter sequence and approved final messaging/contact details.

Steps:
1. Present a proposed resolution connecting the ending to the door and room story.
2. Implement approved cinematic closure and final copy.
3. Add direct contact links or an approved enquiry workflow. If a backend or external service is required, request any necessary configuration or credentials securely; never fabricate them.
4. Include replay, skip-to-work, skip-to-contact and clear navigation options as appropriate.
5. Ensure a visitor can access work and contact without completing every animation.
6. Verify that the ending and replay restore deterministic animation states.

**Acceptance criteria:** Story reaches a satisfying resolution; calls to action are accessible and functional as configured; no broken anchor links or fabricated contact information; replay/direct navigation works; overall flow is coherent.

**Gate:** STOP. Obtain full narrative approval before production optimization.

### Phase 9 — Production readiness and deployment preparation

**Entry:** All scene and asset approvals complete.

Steps:
1. Audit model geometry, texture formats/resolution, draw calls, lighting, shadows, post-processing, decoding and video bandwidth.
2. Profile real runtime CPU/GPU/memory and frame timing on available hardware. Record measured results, hardware and constraints.
3. Optimize entrance loading and progressive chapter preloading; test slow connections and asset failure.
4. Implement adaptive quality and simplify expensive effects on lower-capability devices.
5. Test desktop, tablet and mobile viewport compositions where supported; test touch, trackpad, mouse wheel, keyboard and reverse scrolling.
6. Audit semantics, contrast, focus indicators, reduced motion, skip links, captions for meaningful media and non-WebGL fallback.
7. Test project navigation, media playback, errors, history, replay and contact functionality. Do not send test enquiries to external recipients without approval.
8. Run production build and all applicable lint/tests. Inspect the built site, not just source code.
9. Prepare deployment instructions, environment configuration, asset provenance records and rollback strategy. Report remaining limitations.
10. Request explicit approval before publishing or replacing any existing site.

**Acceptance criteria:** Production build works; known critical issues are resolved; measured performance and test coverage are documented; required accessibility and fallback features work; actual asset permissions and contact details are verified; no unapproved placeholder assets remain.

**Gate:** STOP. Present readiness report and request deployment approval. No deployment is authorized by this roadmap alone.

---

## 6. Cross-phase testing and quality standards

### Animation and visuals

- Validate story frames at 0%, 25%, 50%, 75% and 100% of each chapter, plus any critical transition points.
- Test reversing, rapidly scrolling, stopping mid-animation, resizing and entering via a direct navigation control.
- Inspect lighting, text legibility, character pose, collision/clipping, flickering, texture seams, screen orientation and continuity.
- Ensure animations do not permanently hide content when scripts or assets fail.

### Performance

Set measurable budgets in Phase 0, refined after actual asset profiling. Suggested initial targets for discussion:

- Smooth motion on capable desktop hardware; target 60 FPS only where feasible and measured.
- Aim for roughly 16.7 ms frame time at 60 FPS, or a stable adaptive lower-quality tier where necessary.
- Keep initial transfer small enough to show the entrance promptly; defer room and portfolio media until needed.
- Avoid loading all video files or high-resolution environment textures at startup.
- Record critical asset sizes, texture dimensions, draw calls, triangle counts, frame timing and memory behavior where tools permit.
- Never claim universal frame rates or performance guarantees without measurements.

### Accessibility and UX

- Semantic headings, descriptive links and keyboard-accessible controls.
- Visible focus indicators; optional skip/replay controls; no mandatory scroll trap.
- Respect reduced-motion preferences with meaningful alternative navigation and content.
- Use a simpler responsive layout rather than sacrificing legibility or usability for identical 3D choreography.
- No unsolicited sound; provide explicit controls if audio is included.

### Verification evidence

At each phase, record the commands actually run, test results and observed render behavior. If runtime rendering, mobile testing or another capability is unavailable, state that limitation explicitly. Never treat a successful compile as proof that visual behavior is correct.

---

## 7. Persistent project documentation

### README.md
Vision, setup, prerequisites, commands, architecture, development workflow, asset management, and deployment guidance.

### ASSET_MANIFEST.md
For each asset, record ID, description, scenes, references, creator/source and permission, editable source path, runtime export path, scale/pivots, material/texture setup, rig/animation requirements, size and geometry metrics, status, validation evidence, approval and blockers.

Suggested statuses: NEEDS ASSESSMENT → AWAITING REFERENCES → IN PRODUCTION → VALIDATING → AWAITING APPROVAL → APPROVED. Use BLOCKED when necessary.

### PROJECT_STATUS.md
Authorized phase/substep, completed work, changed files, accepted assets, unresolved issues, technical decisions, validation results, owner approvals and exact proposed next step.

Starting status: **Phase 0 — authorized; Phase 1–9 — not authorized.**

### ROADMAP.md
Maintain this roadmap as the approved execution contract. Propose revisions when requirements change; do not silently change scope or remove approval gates.

---

## 8. Initial instruction to Codex

**Execute Phase 0 only.**

Read and aggressively follow `AGENTS.md` and `FRONTEND_DESIGN.md`, inspect the repository and references, verify available tools, prepare the asset inventory and project documentation, and report what inputs are required for the first asset batch.

Do not start implementing the complete frontend. Do not begin production modeling yet. Do not proceed to Phase 1 until the owner explicitly approves the assessment and asset-production plan.

End with **AWAITING APPROVAL**.
