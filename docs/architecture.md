# Architecture

The project has two cleanly-separated front-ends sharing the same physics
ideas (but **not** the same code).

```
┌──────────────────────────────────────────────────────────────────────────┐
│                       AMO Experiment Simulator                           │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│   ┌─────────────────────────┐         ┌──────────────────────────────┐   │
│   │  Python  library        │         │  Browser playground           │   │
│   │  (amopy/)               │         │  (playground/index.html)      │   │
│   ├─────────────────────────┤         ├──────────────────────────────┤   │
│   │  ・3 physics layers     │         │  ・Three.js 3-D scene         │   │
│   │     – ray (ABCD)        │         │  ・Drag-and-drop palette      │   │
│   │     – Gaussian beam     │         │  ・Live ray tracer            │   │
│   │     – wave optics       │         │  ・6 analysis tabs            │   │
│   │  ・Jones polarisation   │         │  ・Theme switcher             │   │
│   │  ・Components share API │         │  ・Save / Load / Undo / Redo  │   │
│   │  ・49 pytest tests      │         │  ・Model Library (GLB/STL)    │   │
│   └─────────────────────────┘         └──────────────────────────────┘   │
│            ▲                                       ▲                     │
│            │                                       │                     │
│      Used for batch sweeps,                  Used for layout design,     │
│      reproducible PNG figures,               teaching, visual debugging  │
│      and unit tests.                         and quick experiments.      │
│                                                                          │
└──────────────────────────────────────────────────────────────────────────┘
```

## Why two front-ends?

* The **Python library** is the source of truth for physics.  Its formulas
  are in real units, its tests pin them to analytic results (Gaussian
  focal spot = λf/πw₀, Fabry-Pérot finesse = π√r/(1−r), etc.).
* The **browser playground** is a teaching / exploration tool.  It
  re-implements the same physics in JavaScript, scaled to centimetre
  world units, with a 2-D meridional model that's easier to render in
  real time.  It links back to the Python concepts (modeChain
  bookkeeping mirrors the Python ABCD path) but does **not** call into
  the Python code.

If you change a physics formula, change it in **both** places — and add
a test in `tests/test_regressions.py`.

## Python package layout

* `amopy/core/` — primitive states (Ray, GaussianBeam, JonesVector,
  Wavefront).
* `amopy/components/` — optical elements that act on those states.
* `amopy/propagation/` — ABCD composition + free-space (angular-
  spectrum / Fresnel) kernels.
* `amopy/visualize/` — matplotlib helpers used by the example scripts.
* `amopy/system.py` — the `OpticalSystem` container that walks elements
  in z-order and applies them to whichever state you propagate.
* `amopy/_compat.py` — drop-in replacements for the few `scipy.special`
  functions the package needs, in case scipy isn't installed.

## Playground layout

* CSS at top of `playground/index.html` defines two themes via CSS
  variables (`:root` for dark, `body.light` for light).
* HTML body is a CSS Grid: header / palette (left) / canvas-area
  (centre) / inspector (right).  All three columns get
  `min-height: 0` so internal `overflow-y: auto` scrollbars actually
  appear.
* Module script:
  1. Imports + theme/toast helpers
  2. Three.js scene, cameras, controls
  3. `Table` and `Component` classes
  4. `traceAllRays()` — switch-based ray tracer
  5. `drawRays`, `drawBeamCones`, `drawFiberLinks` — Three.js rendering
  6. `renderInspector` — long if/else, one branch per type
  7. Six analysis-tab painters (Canvas2D)
  8. History stack (undo/redo)
  9. Save / Load (localStorage + file I/O)
  10. Model Library (GLB/STL)
  11. Boot — `loadDemo()` populates the suggested layout

## Adding a new physics formula

The decisive question: is it a *layer* (something that changes how
ray/Gaussian/wave evolves between elements) or a *component* (a single
optical element)?

* New **layer** → touch `amopy/core/`, `amopy/propagation/`, and
  `OpticalSystem.propagate_*`.  Add tests for the analytic limits.
* New **component** → see `CONTRIBUTING.md` § "Adding a new component".
