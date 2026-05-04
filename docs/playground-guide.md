# Browser playground — user guide

`playground/index.html` is a self-contained Three.js application.  Open
the file in any modern browser (Chrome, Edge, Firefox, Safari).  No
install, no build step.  When you launch it for the first time a sample
two-table layout loads automatically.

## Header bar

| Control | Action |
|---|---|
| **Beam Probe** | Toggle interactive ray inspection.  Hover any segment for λ / I / w(z) / Δν / path z.  Esc to exit. |
| **Reset View** | Recentres both 2-D and 3-D cameras. |
| **Breadboard** | Removed — see CHANGELOG. |
| **Add Table** | Adds an empty optical table to the right of the existing ones. |
| **Snap** | When ON, components snap to the 25 mm hole grid (a real 1-inch optical-table pitch). |
| **💾 Save** | Writes the layout to localStorage (single slot, overwrites previous). |
| **Shift + 💾 Save** | Same, plus downloads a `.json` file as a backup. |
| **📂 Load** | Restores from the localStorage slot. |
| **Shift + 📂 Load** | Imports a `.json` file from disk. |
| **Theme** | Dark / Light.  Persisted across reloads. |
| **↶ Undo / ↷ Redo** | 100-step history.  Ctrl+Z / Ctrl+Shift+Z (or Ctrl+Y) keyboard shortcuts. |
| **Clear All** | Removes every component (history captures one undo step before). |
| **Show Suggestion** | Loads the reference two-table layout that exercises every component. |

## Mouse + keyboard

| Action | How |
|---|---|
| Add a component | Click any item in the left palette |
| Move a component | Left-click + drag |
| Move a table (with everything on it) | Left-click an empty area of the table + drag |
| Select a component | Left-click |
| Edit parameters | Use the right-hand inspector |
| Rotate (continuous) | Inspector slider, or `R` key (1° per press, Shift+R = 15° per press) |
| Delete | `Delete` key (NOT Backspace), or "Delete" button |
| Orbit camera | Right-click + drag (3-D view) |
| Pan camera | Shift-drag, middle-mouse, or arrow keys |
| Zoom | Mouse scroll |
| Beam Probe | Toggle from header, then hover any ray segment |

## Tabs (bottom row)

| Tab | Shows |
|---|---|
| **3-D View** | Default — Three.js 3-D scene |
| **◍ Spectrum Analyzer** | Detuning relative to nearest laser carrier; expands EOM cascades into Bessel combs |
| **📈 Target Frequencies** | Live AOM / EOM frequencies as bars |
| **〰 β Stability** | Two-mirror cavity g₁·g₂ stability vs. arm length (helper text appears when no cavity) |
| **⏃ Resonator** | Airy transmission with FWHM shading; auto-detects facing-mirror cavity or falls back to a default 10 cm cavity (helper text printed) |
| **📐 w(z) Beam Caustic** | Gaussian beam envelope through every focusing element in the path, with focal-spot annotations |

## Inspector (right panel)

Shows the parameters of the currently-selected component.  Different
component types expose different controls:

* **Laser** — wavelength, power (mW slider), polarisation angle (with
  live ellipse preview), beam waist w₀.
* **Lens / Objective** — focal length, NA, aperture, AR band,
  transmission, working distance, FOV, housing OD/L.
* **AOM** — RF frequency, sound velocity, order, efficiency.
* **EOM** — modulation frequency, depth.
* **SLM** — pattern (flat / grating / lens / vortex), period, amplitude,
  pixel pitch, phase levels, plus a per-order efficiency table for
  grating mode.
* **Filter** — centre wavelength, FWHM, peak transmission, super-Gaussian
  order; live readout at the laser wavelength.
* **Isolator** — design wavelength, transmission, isolation dB, Faraday
  45° rotation toggle.
* **TA** — output power slider 100–4000 mW, seed-saturation power, seed
  threshold, wavelength band; live P_in / P_out / gain dB.
* **CCD** — sensor size, pixel size, vis-floor, autoZoom toggle, plus
  live 2-D heatmap, X/Y profile plots with 1/e² markers, and a numerical
  table (total power, w_x, w_y, spot Ø, spot area, peak irradiance).
* **WFS** — aperture, lenslet pitch, lenslet f; renders the OPD as a 3-D
  isometric surface with PV / RMS readout in waves.
* **Pol-meter** — Stokes vector, DoP, ψ, χ, polarisation ellipse trace.
* **Power-meter** — wavelength response, sensor diameter, calibrated
  range, big-digit LCD readout.
* **Detector** — sensor diameter slider; reports incident vs captured
  power and Gaussian capture fraction η = 1 − exp(−2R²/w²).
* **Computer** — auto-discovers connected sensors via cables and
  mirrors each one's live display in the inspector body.
* **Cable** — pick endpoint A and endpoint B (PC + a sensor by id).

## Model Library (bottom-right panel)

Drop a `.glb`, `.gltf`, or `.stl` file onto the drop zone (or click to
browse).  After upload, choose which component type to replace.  Every
existing and future component of that type then renders with your CAD
model.  "Remove" un-binds a single type; "Clear All Models" removes
every override.
