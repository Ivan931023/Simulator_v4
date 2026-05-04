# Session Handoff — AMO Experiment Simulator

> **For the next Claude session.**  Read this file first.  It records the
> project's state, the user's preferences, the conventions baked into the
> code, and the work already done in the previous session, so a fresh
> conversation can continue editing without re-discovering everything.

---

## 1.  What this project is

A **two-pronged optical-path simulator for atomic, molecular and optical
(AMO) physics**.

* **Python library `amopy/`** — three physics layers (paraxial ray, Gaussian
  beam, scalar wave optics) sharing the same component objects.  Used for
  scripting, batch sweeps, reproducible plots, and verified by 49 pytest
  tests.
* **Browser playground `playground/index.html`** — a single self-contained
  HTML file that loads in any modern browser (no build step).  Three.js 3-D
  optical table with drag-and-drop components, live ray tracing, six
  analysis tabs, theme switcher, undo/redo, save/load, JSON import/export,
  GLB/STL Model Library, Computer + Cable monitoring.  This is where 95 %
  of recent work has happened.

The Python layer is **stable** and fully tested (49/49 passing).  The
browser playground is the actively-iterated front-end.

---

## 2.  User's stable preferences (DO NOT VIOLATE)

These were learned over many turns.  Treat them as invariants:

1. **`#ID` always BEFORE the component name.**  Every label everywhere —
   3-D sprite (`#1 LASER`), inspector title (`#1 Laser`), stats line
   (`#3 det: …`), Target-Frequencies chart (`#1 AOM: 80 MHz`), Computer's
   mirrored sensor headers (`#5 CCD`).
2. **Counter resets on `Show Suggestion` / `Clear All`** — `_id = 0` and
   `_tableSeq = 0` are reset inside `clearAll()` and `clearAllTables()`.
3. **CCD live profile + WFS + Pol-meter previews always BLACK background**
   (even in light theme) — they are instrument displays.  Hard-coded
   `#0a0d12`, **never** `var(--analysis-bg)`.
4. **Light theme has NO drop shadows.**  `--shadow-strong: transparent` in
   `body.light`, plus explicit `box-shadow: none` on toast / tooltip.
5. **Light theme: floor disc HIDDEN.**  `applyTheme('light')` sets
   `floor.visible = false` (otherwise a big grey disc covers everything).
6. **Theme label text: white in dark, black in light.**  Header `Theme`
   label uses `var(--fg)`, not `var(--fg-dim)`.
7. **Backspace edits text — only the Delete key removes a component.**
   Keyboard handler returns early when an INPUT/TEXTAREA/contentEditable
   has focus.
8. **Continuous (`step="any"`) sliders for every angle / continuous param.**
   Use `angleSliderRow`, `linearSliderRow`, `numRow` helpers.
9. **No emojis in code unless the user explicitly says so.**  Toast titles
   like `💾 Saved`, `📂 Loaded`, `✻ Suggested layout` are pre-existing and
   intentional, but don't sprinkle new ones.
10. **History is debounced for slider drags.**  Plain edits use
    `pushHistory`; slider `input` events use `pushHistoryDebounced`
    (250 ms).  Inside `clearAll()` history is suspended.
11. **Mirror physics convention.**  Reflective glass on the FRONT (-X)
    face, knobs on the BACK (+X) — see "Mirror mesh" notes below.
12. **Splitter / folding-mirror angle convention in the demo.**  All BS
    reflected arms go NORTH (-Z), sharing a row with the PBS V-port
    (which the tracer hard-wires to -Z).  Splitters sit at `-π/4`
    (worldNormal NW); folding mirrors that catch the NORTH arm sit at
    `+3π/4` (worldNormal SE — the *opposite* sign rotated by π).  They
    are NOT the same angle: BS is two-sided in the tracer, but mirrors
    have a front-face filter (`denom < 0` only), so the mirror's normal
    must face TOWARD the incoming NORTH-going beam, not away from it.
    See section 6 for the full angle table and a verification snippet.

---

## 3.  Project file map (current)

```
amo_experiment_simulator/             ← project root
├── README.md                         ← user-facing intro, install, usage
├── SESSION_HANDOFF.md                ← THIS FILE — read first in a new session
├── CHANGELOG.md                      ← every notable change since v0.1
├── CONTRIBUTING.md                   ← workflow + invariants for editors
├── LICENSE                           ← MIT
├── pyproject.toml                    ← package metadata (name, deps, ruff/mypy)
├── requirements.txt                  ← runtime + test deps
├── run_tests.py                      ← bundled pytest-free test runner
├── .gitignore
│
├── amopy/                            ← Python package (importable as "amopy")
│   ├── __init__.py
│   ├── _compat.py                    ← scipy fallbacks (Bessel, Voigt)
│   ├── system.py                     ← OpticalSystem container
│   ├── core/
│   │   ├── ray.py                    ← Ray, RayBundle, ABCD matrices
│   │   ├── gaussian_beam.py          ← q-parameter
│   │   ├── jones.py                  ← Jones vectors / matrices
│   │   └── wavefront.py              ← 2-D scalar field, angular-spectrum
│   ├── components/
│   │   ├── base.py                   ← OpticalElement abstract base
│   │   ├── basic.py                  ← Mirror, Lens, BS, Aperture, CCD
│   │   ├── polarization.py           ← HWP, QWP, LinearPolarizer, PBS
│   │   ├── active.py                 ← AOM, EOM, PhaseSLM
│   │   └── amo.py                    ← FabryPerot, AtomicVaporCell, Fiber, Isolator
│   ├── propagation/
│   │   ├── abcd.py                   ← compose ABCD through a system
│   │   └── fresnel.py                ← angular-spectrum + Fresnel kernels
│   └── visualize/
│       └── plot2d.py                 ← matplotlib helpers
│
├── playground/
│   └── index.html                    ← THE big front-end (~7800 lines, single file)
│
├── examples/                         ← 7 runnable scripts that produce PNGs
│   ├── 01_thin_lens_focus.py
│   ├── 02_gaussian_focus_wave_optics.py
│   ├── 03_polarization_qwp.py
│   ├── 04_fabry_perot.py
│   ├── 05_atomic_absorption.py
│   ├── 06_aom_double_pass.py
│   ├── 07_mot_telescope.py
│   └── …png screenshots
│
├── tests/                            ← pytest suite (49 tests, all passing)
│   ├── test_components.py
│   ├── test_gaussian.py
│   ├── test_jones.py
│   ├── test_ray.py
│   ├── test_regressions.py           ← regression tests for fixed bugs
│   └── test_wavefront.py
│
├── docs/                             ← deeper docs (ADD CONTENT, don't restructure)
│   ├── architecture.md
│   ├── components.md
│   ├── playground-guide.md
│   └── physics-reference.md
│
├── scripts/
│   ├── check_html.py                 ← brace/paren/bracket balance check
│   └── legacy/
│       └── update.py                 ← stale playground-template generator
│
└── .github/workflows/tests.yml       ← CI: pytest on Python 3.10/3.11/3.12
```

* The Python package is still imported as **`amopy`** (`import amopy`) for
  backwards compatibility with all examples and tests.  Only the **PyPI
  project name** in `pyproject.toml` changed to
  `amo-experiment-simulator`.
* Don't move folders without updating `pyproject.toml`'s
  `[tool.setuptools.packages.find].include` and the test imports.

---

## 4.  How to verify you didn't break anything

After every meaningful edit:

```bash
# 1. JS / HTML structural sanity (catches stray braces / parens fast)
cd <project_root>
python scripts/check_html.py

# 2. Python physics regressions
python run_tests.py        # bundled runner, no pytest needed
# or
pytest -q                  # if pytest is installed
```

Expected: HTML balance lines should be EQUAL (Open == Close); tests should
print `49 passed, 0 failed`.

If a Python test fails, you almost certainly changed the physics layer —
re-read `tests/test_regressions.py` first; that file documents the bugs
that have been fixed and the invariants we keep.

For the playground, the user verifies visually.  When you change anything
in `playground/index.html`, also run `python scripts/check_html.py` — the
file is a single 7800-line `<script type="module">` block where one stray
brace breaks everything.

---

## 5.  Components currently in the playground

| Type ID    | 3-D label | Notes |
|---|---|---|
| `laser`    | LASER  | mW power slider, λ slider, polAngle ellipse preview, beam waist w₀ |
| `lens`     | LENS   | thin-lens ABCD; uses modeChain to feed CCD/WFS focal physics |
| `objective`| OBJ    | high-NA microscope objective (NA, f, aperture, AR band, T %) |
| `mirror`   | MIRROR | reflective face on -X (FRONT); knobs on +X (BACK) |
| `bs`       | BS     | non-polarising beam splitter (transmittance) |
| `pbs`      | PBS    | polarising BS — V-port reflection direction is HARD-WIRED to -Z (north) regardless of cube rotation; the H-port stays on the incoming axis |
| `polarizer`| POL    | wire-grid look + axis tick that rotates with `params.angle` |
| `hwp`      | HWP    | half-wave plate, axis slider |
| `qwp`      | QWP    | quarter-wave plate, axis slider |
| `filter`   | FILTER | bandpass; T(λ) = T_peak·exp(−((λ−λ₀)/Δ)^(2k)); glass tint follows centerNm |
| `isolator` | ISO    | Faraday isolator (Thorlabs IO-3D-780-VLP defaults); optional 45° pol rotation |
| `aom`      | AOM    | Bragg deflection θ = order·λ·f_RF/v_s; appends order·f_RF to ray.freqOffset |
| `eom`      | EOM    | sideband generator; appends `{fMod, depth}` to ray.eomChain |
| `slm`      | SLM    | LCoS phase-only; modes flat / grating / lens / vortex; multi-order grating with sinc²(m−n) weights |
| `ta`       | TA     | tapered amplifier; soft-saturation P_out = P_max·(1 − exp(−P_in/P_sat,seed)); Toptica BoosTA pro defaults |
| `fiber`    | FIBRE  | needs a paired fiber with same `pairId`; couples by `coupling` (0..1) |
| `detector` | DET    | finite aperture, captures Gaussian fraction 1−exp(−2R²/w²), shows real power in mW |
| `pmeter`   | P-MTR  | calibrated power meter with wavelength response, big LCD readout, bar-graph |
| `ccd`      | CCD    | 2-D heatmap + X profile + Y profile + spot diameter + spot area + total power |
| `wfs`      | WFS    | Shack-Hartmann; renders OPD as **isometric 3-D surface** (viridis cmap, painter's algorithm) with PV / RMS readout |
| `polmeter` | POL-M  | polarisation analyser; live ellipse + Stokes + DoP + ψ + χ |
| `computer` | PC     | laptop 3-D model; mirrors all connected sensors in its inspector |
| `cable`    | CABLE  | data link from PC to one sensor (endpointA / endpointB by component id) |
| `scope`    | SCOPE  | Tek MSO-style oscilloscope; series preset (3 MDO / 4 MSO / 5 B / 6 B), live channel screen on chassis + inspector + PC mirror; **no optical interaction** (early-skipped in tracer) |
| `awg`      | AWG    | Tek AWG70000B-series arb-waveform generator; model preset (70001B / 70002B), live screen, full waveform/freq/amp/phase controls; **no optical interaction** |
| `vaporcell`| Cs CELL| Cs-133 vapor cell; 1:1:3 borosilicate cuvette, long axis along optical path; Doppler-broadened Voigt absorption on D1/D2 lines via `_vaporCellTransmission`; user controls T (−20..250 °C), cell length (1..20 cm), and auto-vs-override density |
| `slave`    | SLAVE  | Injection-locked diode-laser source; only emits when seeded above `seedThreshold_mW`; output λ locked to seed.wavelength, intensity = `outputPower_mW`; LED greens when locked, dark otherwise |
| `atomicclock`| CLOCK | Frequency-reference instrument; presets for CSAC SA.45s / MAC-SA5X / SRS PRS10 / Microsemi 5071A / iMaser 3000.  Mesh size adapts to chip-scale vs benchtop.  No optical interaction (early-skipped) |
| `ionpump`  | ION PUMP | UHV sputter-ion pump; presets for Agilent VacIon Plus 20/55/75/150/300, Gamma NEXTorr Z 100, Gamma TiTan 600.  Mesh scales with pump speed.  No optical interaction |
| `aod`      | AOD     | Acousto-Optic Deflector; six commercial presets, Bragg deflection scales with user-tuned `currentRF_MHz` |
| `iris`     | IRIS    | Variable aperture; rays with transverse offset > `currentAperture_mm/2` are blocked.  Mesh is a metal ring whose inner radius follows the slider |
| `fibereom` | fEOM    | Fiber-coupled LiNbO₃ MZ; behaves like a `fiber` pair but adds sidebands via `eomChain`.  Seven commercial presets |
| `splitter` | SPLIT   | N×M star coupler; both port counts ∈ {1,2,4,6,8} (outputs ≥ 2).  Output rays fan out ±~3° per port |
| `lo`       | LO      | Local Oscillator (RF source); five commercial presets.  No optical interaction |
| `phaseshifter`| φ    | RF Phase Shifter; six commercial presets.  Knob pointer follows phase live |
| `mixer`    | MIX     | RF Mixer with RF/LO/IF SMA ports; six commercial presets |
| `servo`    | SERVO   | Servo amplifier (PID lock); six commercial presets.  ENGAGE LED lights green when locked |
| `lockin`   | LOCK-IN | Lock-in amplifier; five commercial presets.  CanvasTexture display shows X/Y/R/θ |
| `mmfiber`  | MM-FIBRE | Multimode fiber paired-coupler; Corning OM4/OM5, Thorlabs FG-/FT-/M-series.  Wider waist on emit (loss of spatial coherence) |
| `pmt`      | PMT     | Photomultiplier tube; seven Hamamatsu / ET presets.  QE × gain → photoelectron rate |
| `apd`      | APD     | Avalanche photodiode; six Excelitas / Hamamatsu / Thorlabs presets.  Photon-counting vs analogue mode |
| `flipmirror`| FLIP-M | Flip mirror; six Thorlabs / Newport presets.  IN/OUT toggle rebuilds the mesh; OUT lets light pass through |
| `pulsegen` | PULSE GEN | Digital pulse generator; seven SRS / QC / BNC / Highland presets |
| `mwtx`     | MW TX   | Microwave transmitter (signal gen + horn); four presets.  EIRP readout |
| `mwrx`     | MW RX   | Microwave receiver (horn + spectrum analyser); four presets |
| `att`      | ATT     | RF attenuator; seven Mini-Circuits / HP / Aeroflex / Pasternack presets |
| `calcite`  | CALCITE | Calcite Wollaston / Rochon prism; six Thorlabs / Newport / B Halle / Karl Lambrecht presets.  Splits o/e rays at ±half the split angle |
| `gtp`      | GTP     | Glan-Thomson polariser; eight Thorlabs / B Halle / Newport / Karl Lambrecht presets.  ER 10⁵–10⁶ |

To add a new component type **N** you must touch:

1. **palette button** at the top of `<body>` (HTML)
2. `_defaultParams()` switch (~line 1640)
3. `aperture()` switch (~line 1810)
4. **3-D mesh** in `_buildMesh()` switch (~line 1970)
5. **face-front check** in the tracer (single line of `c.type !== 'N'` at the
   `denom > 0 && …` guard)
6. **tracer case** (~line 3000)
7. **inspector branch** (`else if (c.type === 'N')`, ~line 4180)
8. inspector title map + 3-D label map + mirrored-sensor block (if it's a
   diagnostic shown on PC)
9. Reset its diagnostics inside `scheduleRetrace` (`for (const c of components)
   { if (c.type === 'N') { c.lastX = 0; … } }`)

**Pure data / electrical instruments** (PC, CABLE, SCOPE, AWG) skip
the optical tracer entirely — they are added to the
`if (c.type === 'computer' || c.type === 'cable' || c.type === 'scope'
    || c.type === 'awg') continue;` list right after the laser-skip in
`traceAllRays()`.  Their `_buildMesh` cases are normal but their
`aperture()` only matters for the click-pick raycaster.

**Model Library / external models** (`externalModels` Map<id, entry>):
each upload is a *persistent* entry with `{ id, name, source, object,
assignedType }`.  Selecting an entry (`setSelectedExternalModel(id)`) is
**mutually exclusive** with regular `setSelected(component)` — both
clear the other so `renderInspector()` always has exactly one mode to
render.  When an entry is selected, `_renderExternalPreview()` clones
its `object` onto `_externalPreviewGroup` (a Group on the scene) at a
fixed slot `(0, 6, 60)` together with a glowing accent pedestal + ring
+ `PREVIEW: <filename>` sprite.  `_buildMesh()` looks up
`_findAssignedExternalModel(this.type)` instead of the old
`customModels.get(type)` — `assignedType` is per-entry now, not the
key.  Apply / Revert / Remove all funnel through `_refreshComponentsOfType`
to rebuild affected component meshes.

**Components with a CanvasTexture screen** (SCOPE, AWG) follow this
pattern: `_buildMesh` creates a `<canvas>` element, paints it once via
a `_paintXxxScreen(canvas, params)` helper, wraps it in a
`THREE.CanvasTexture`, applies it as both `map` and `emissiveMap` on a
plane mounted on the chassis -X face, and stashes both the canvas and
the texture on the component (`c._scopeScreenCanvas` / `_scopeScreenTex`,
`c._awgScreenCanvas` / `_awgScreenTex`).  The inspector calls
`_scopeRefresh(c, previewId)` / `_awgRefresh(c, previewId)` whenever a
slider moves to (a) re-paint the chassis canvas, (b) set
`tex.needsUpdate = true`, and (c) mirror the same paint into the
inspector preview.  Same painter is also re-used by
`_renderMirroredSensor` so the PC's monitor view stays consistent.

---

## 6.  The hard-won "demo angle table" (Show Suggestion)

After many rotation bugs, here's the angle convention that finally works.
Three.js right-handed `applyAxisAngle((0,1,0), α)` maps `(-1, 0, 0)` →
`(-cos α, 0, +sin α)`.

**The trap:** the BS is two-sided in the tracer (in the front-face
exception list), but the mirror is one-sided (`denom < 0` required).
So a BS and the folding mirror that catches its reflected arm need
different rotation angles, even though their reflective faces look like
parallel diamonds in the diagram.

For an arm going NORTH (the demo's convention), the angles are:

| Element        | Rotation | worldNormal              | One-/two-sided | Notes |
|---|---|---|---|---|
| BS at -π/4     | -45°  | `(-0.71, 0, -0.71)` (NW) | two-sided | reflects `(1,0,0)` → `(0,0,-1)` NORTH |
| Mirror at +3π/4| +135° | `(+0.71, 0, +0.71)` (SE) | one-sided | catches `(0,0,-1)` NORTH at front face → `(1,0,0)` EAST |
| BS at +π/4     | +45°  | `(-0.71, 0, +0.71)` (SW) | two-sided | reflects `(1,0,0)` → `(0,0,+1)` SOUTH |
| Mirror at -3π/4| -135° | `(+0.71, 0, -0.71)` (NE) | one-sided | catches `(0,0,+1)` SOUTH at front face → `(1,0,0)` EAST |

A mirror at the *same* angle as the BS (e.g. both at `-π/4`) presents its
**back face** to the reflected arm — `denom > 0` — and the tracer rejects
the hit; the reflected ray sails straight past.  This was the May 2026 bug.

Verify with numpy:
```python
import numpy as np
def rot_y(a, v):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]]) @ np.array(v, dtype=float)
def reflect(d, n):
    n = n / np.linalg.norm(n);  return d - 2*(d @ n)*n
# BS reflects EAST → NORTH
n_bs = rot_y(-np.pi/4, [-1,0,0])
print(reflect(np.array([1.,0,0]), n_bs))   # → (0, 0, -1)  NORTH
# Mirror catches NORTH at front face, reflects EAST
n_m  = rot_y(+3*np.pi/4, [-1,0,0])
print(np.array([0.,0,-1]) @ n_m,           # → -0.707 (denom < 0 = front)
      reflect(np.array([0.,0,-1]), n_m))   # → (1, 0, 0)  EAST
```

The current Show Suggestion sends **every reflected arm NORTH**.  All
splitters at `-π/4`; all folding mirrors at `+3π/4`.  The PBS V port is
hard-coded to -Z (the tracer rotates the incoming direction by +π/2
about +Y) so it shares the same row, and its catching mirror is also at
`+3π/4`.

If you change the demo to send a branch SOUTH instead, you need
`BS = +π/4` AND `mirror = -3π/4`.

> Historical note: prior versions of this handoff and `loadDemo()` had
> first the sign inverted (BS+π/4, mirror+π/4 — sent SOUTH but mirror was
> back-face), and then both at `-π/4` (BS reflected NORTH but mirror was
> still back-face).  The asymmetry between two-sided BS and one-sided
> mirror is the load-bearing detail.

---

## 7.  Things still to polish (open follow-ups)

These have been raised by the user but are not necessarily finished:

* **Cable endpoints draggable** — currently endpoints are picked through
  the inspector dropdown (or auto-set in the demo).  An earlier turn
  proposed making the cable's two endpoints visually-draggable handles
  that snap to nearby sensors / PC.  That work is **not** implemented.
* **PBS V-port direction follows worldNormal** — currently hard-wired to
  -Z; making it depend on rotation would let the demo place V branches
  south too.
* **Caustic Y-axis** — currently uses `wTransform = sqrt(w)` when the
  dynamic range is large.  Could expose a toggle for true log scale.
* **Beam Probe in 3-D viewport** — works; on light-theme backgrounds the
  tooltip might benefit from a slightly stronger border.
* **Examples could use a CCD/WFS in Python** — `tests/test_regressions.py`
  exercises CCD/WFS already, but no `examples/0X_*.py` shows them.

---

## 8.  How to read the playground source (`playground/index.html`)

It's one file, ~7800 lines.  Cleanest mental model:

1. **CSS** at top — lots of CSS variables; light theme overrides under
   `body.light { … }`.
2. **HTML body** — header bar, palette (left), canvas-area (centre with 2-D
   on top + tab-bar + 3-D / analysis on bottom), inspector (right) + Model
   Library section.
3. **Module script** (`<script type="module">`):
   * Imports (three, OrbitControls, GLTFLoader, STLLoader)
   * Theme + toast helpers + Beam Probe
   * Three.js scene / cameras / controls / drag state
   * `Table` class
   * `Component` class — `_defaultParams`, `aperture`, `_buildMesh`,
     `_addLabelAndSym`, `setSelected`, `setRotation`, `_refreshSlmPattern`,
     `updateTransform`, **per-type cases inside `_buildMesh`**.
   * Tracer: `traceAllRays(componentList)` walks a queue, finds nearest
     hit, applies per-type effect via switch — this is the heart of the
     simulator.  Each branch calls `inherit(ray, segLen_cm)` so
     `pathLength_cm` / `waist0_mm` / `freqOffset` / `eomChain` /
     `modeChain` propagate.
   * Cone visualisation `drawBeamCones`, fiber link visualisation
     `drawFiberLinks`, ray rendering `drawRays`.
   * Inspector (`renderInspector`) — one giant `if/else` chain, one branch
     per component type.
   * Model Library (`customModels` map, `_initModelLibrary`,
     `loadModelFile`).
   * History stack, save/load (single-slot localStorage + Shift+ JSON file
     download/upload).
   * Six analysis-tab painters: `drawSpectrum`, `drawTargets`, `drawBeta`,
     `drawResonator`, `drawCaustic`.
   * `loadDemo()` — bottom of the file.  Carefully laid out 2-D grid of
     components on two tables, with a PC + 6 cables.

---

## 9.  Quick "I'm new here, what do I do?" recipe

Suppose the user asks "the BS angle is wrong somewhere" or "this sensor
isn't getting light":

1. Read this file first (you're doing it!).
2. Look at the demo in `playground/index.html` → `function loadDemo()`.
3. Trace the suspected ray path mentally using §6's angle table.
4. Edit only the specific lines needed; don't reflow nearby code.
5. Run `python scripts/check_html.py` — must say all balanced.
6. Run `python run_tests.py` — must say `49 passed`.
7. Reply with what you changed (file + line range + reason).

If they ask for a new component, follow §5's 9-step checklist.

If they ask for a new analysis tab, look at `drawTargets` in
`playground/index.html` — it's the simplest one to copy.
