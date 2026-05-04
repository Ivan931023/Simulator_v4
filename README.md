# AMO Experiment Simulator

[![tests](https://img.shields.io/badge/tests-49%2F49%20passing-brightgreen)]()
[![python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue)]()
[![license](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)

A two-pronged optical-path simulator for **atomic-, molecular- and
optical-physics experiments**.

* **Python library** — three physics layers (paraxial ray, Gaussian beam,
  scalar wave optics) sharing the same component objects.  Use it for
  scripting, batch sweeps, and reproducible figures.  49 pytest tests
  pin every formula to its analytic limit.
* **Browser playground** — a single self-contained HTML file (`playground/index.html`)
  with a Three.js 3-D optical table, drag-and-drop palette, live ray
  tracer, six analysis tabs, dark / light themes, undo/redo, save/load,
  and a Model Library that swaps any element's mesh for your own GLB or
  STL.  Open the file in any modern browser — no install, no build.

## Quick start

### Python

```bash
git clone <repo-url>
cd amo-experiment-simulator
pip install -e .
```

```python
import numpy as np
from amopy import OpticalSystem, GaussianBeam
from amopy.components import Lens

sys = OpticalSystem(wavelength=780e-9)
sys.add(Lens(z=0.10, focal_length=0.05), name="L1")
beam = GaussianBeam.from_waist(w0=2e-3, wavelength=780e-9)
trace = sys.propagate_gaussian(beam, z_end=0.20)
print(f"focal-spot radius: {trace[-1].state.w * 1e6:.1f} µm")
```

Run the example gallery to produce 7 PNG figures:

```bash
python examples/01_thin_lens_focus.py        # ray + Gaussian focusing
python examples/02_gaussian_focus_wave_optics.py
python examples/03_polarization_qwp.py       # HWP+QWP -> circular pol.
python examples/04_fabry_perot.py            # cavity transmission
python examples/05_atomic_absorption.py      # Voigt-broadened Rb-87 D2
python examples/06_aom_double_pass.py        # AOM frequency shift + EOM
python examples/07_mot_telescope.py          # MOT cooling-beam relay
```

Run the test suite:

```bash
pytest -q                  # if you have pytest installed
python run_tests.py        # bundled runner, no external deps
```

### Browser playground

Just **open `playground/index.html` in a browser**.  A two-table
"Source / Prep + Amplify / Image" sample layout loads automatically and
exercises every component.  See **[`docs/playground-guide.md`](docs/playground-guide.md)**
for the full keyboard / mouse / inspector reference.

## What's in the box

| Category | Components |
|---|---|
| **Sources / amplifiers** | Laser, Tapered Amplifier (Toptica BoosTA pro defaults) |
| **Beam shaping** | Thin lens, high-NA Objective, Phase-only SLM (flat / grating / lens / vortex), Mirror, Beam Splitter, Polarising BS |
| **Polarisation** | Linear Polariser, Half-wave plate, Quarter-wave plate |
| **Frequency control** | AOM (frequency-shift + Bragg deflection), EOM (sidebands), Bandpass Filter |
| **AMO-specific** | Optical Isolator (Faraday), Optical Fiber, Fabry-Pérot Cavity, Atomic Vapour Cell |
| **Diagnostics** | Detector (Gaussian-capture photodiode), Power Meter (calibrated head), CCD camera (with X/Y profiles + spot diameter + spot area), Wavefront Sensor (3-D OPD surface), Polarisation Analyser (Stokes ellipse) |
| **DAQ** | Computer (laptop model with mirrored sensor displays), Cable |

Polarisation is handled as a separate Jones channel that composes with
any of the three physics layers.

## Project layout

```
.
├── amopy/                       # Python package (importable as "amopy")
│   ├── core/                    #   Ray, GaussianBeam, JonesVector, Wavefront
│   ├── components/              #   Mirror, Lens, AOM, EOM, SLM, Filter, …
│   ├── propagation/             #   ABCD composition, angular-spectrum kernels
│   └── visualize/               #   matplotlib helpers
├── playground/
│   └── index.html               # Three.js drag-and-drop optical table
├── examples/                    # 7 runnable scripts → PNG figures
├── tests/                       # pytest suite (49 tests, all passing)
├── docs/
│   ├── architecture.md          # how the two front-ends fit together
│   ├── components.md            # reference for every element
│   ├── playground-guide.md      # browser-app user guide
│   └── physics-reference.md     # the formulas the code evaluates
├── scripts/
│   └── check_html.py            # quick brace / paren / bracket balance check
├── SESSION_HANDOFF.md           # for AI assistants picking up where the last session left off
├── CHANGELOG.md
├── CONTRIBUTING.md
└── pyproject.toml
```

## Verified physics

A short selection — see `tests/` for the full list (49 tests):

* Paraxial ray through a thin lens crosses the axis at z = f.
* Gaussian beam waist evolution `w(z_R) = √2 w₀`.
* Lens focal spot `w_focus = λ f / (π w₀)`.
* Jones / Stokes: Malus' law, HWP rotates linear by `2α`, QWP creates
  circular, `S₀² = S₁² + S₂² + S₃²`.
* Fabry-Pérot finesse `F = π√r / (1−r)`.
* EOM Bessel-comb power conservation `Σ_k |J_k(m)|² = 1`.
* AOM frequency shift `Δν = order · f_RF`, deflection
  `θ = order λ f_RF / v_s`.
* Doppler width formula for an atomic vapour cell.
* Single-mode fibre coupling efficiency `4 w₁² w₂² / (w₁² + w₂²)²`.
* Wave-optics focusing matches ABCD prediction to ~5 %.
* PhaseSLM grating: each diffraction order weighted by sinc²(m − n).
* CCD captured power matches input Gaussian beam power within
  discretisation error.

## Documentation

* **[`docs/architecture.md`](docs/architecture.md)** — how the two
  front-ends fit together.
* **[`docs/components.md`](docs/components.md)** — reference for every
  element.
* **[`docs/playground-guide.md`](docs/playground-guide.md)** — browser
  app user guide.
* **[`docs/physics-reference.md`](docs/physics-reference.md)** — the
  formulas the code evaluates.
* **[`SESSION_HANDOFF.md`](SESSION_HANDOFF.md)** — for AI assistants
  that pick up editing in a fresh chat session.
* **[`CONTRIBUTING.md`](CONTRIBUTING.md)** — invariants you must preserve
  when changing the code.

## License

[MIT](LICENSE).
