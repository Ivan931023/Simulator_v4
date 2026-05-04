# Component reference

Every optical element accepts the four propagation methods
`apply_ray`, `apply_gaussian`, `apply_wavefront`, `apply_jones`.  The
default in `OpticalElement` is the identity for each — components only
override the methods they actually affect.

The table below is the canonical list.  See `amopy/components/*.py` for
the source.

## Optical elements (Python `amopy/components/`)

### `basic`

| Class | Purpose | Key parameters |
|---|---|---|
| `Mirror` | base class | reflectivity |
| `FlatMirror` | identity transform on rays / Gaussian | angle_of_incidence, reflectivity |
| `CurvedMirror` | thin-lens equivalent f = R/2 | R, reflectivity |
| `ThinLens` | paraxial bend | focal_length, aperture |
| `BeamSplitter` | scales intensity by transmittance | transmittance |
| `Aperture` | hard-clip rays / wavefront | diameter |
| `CCD` | absorbing 2-D imager | pixel_size, sensor_width, sensor_height, well_depth |

### `polarization`

| Class | Notes |
|---|---|
| `HalfWavePlate` (HWP) | π retardation, fast-axis `angle` |
| `QuarterWavePlate` (QWP) | π/2 retardation |
| `LinearPolarizer` | Malus' law projection |
| `PolarizingBeamSplitter` (PBS) | transmits H, reserves `reflected()` for the V port |

### `active`

| Class | Notes |
|---|---|
| `AOM` | Bragg deflection θ = order·λ·f_RF/v_s; intensity × efficiency; sets `frequency_shift` property |
| `EOM` | phase or amplitude modulator; `sideband_amplitudes(k_max)` returns a Bessel comb |
| `PhaseSLM` | LCoS, four patterns: flat / grating / lens / vortex; `apply_wavefront` writes a quantised phase mask + applies aperture stop |

### `amo`

| Class | Notes |
|---|---|
| `FabryPerotCavity` | exposes `transmission(f)`, `reflection(f)`, `fsr`, `finesse`, `linewidth` |
| `AtomicVaporCell` | Doppler-broadened Voigt; `transmission(f, λ)` returns Beer-Lambert exp(−αL) |
| `OpticalFiber` | mode-matching efficiency 4w₁²w₂²/(w₁²+w₂²)²; insertion-loss in dB |
| `OpticalIsolator` | polariser → 45° rotator on Jones; insertion-loss attenuation |

## Components in the playground (browser)

The browser playground re-implements the same physics in JavaScript
plus a few elements that don't yet exist in Python:

| Type ID | Browser-only? | Notes |
|---|---|---|
| `objective`  | yes | high-NA microscope objective with NA, AR-band, transmission % |
| `filter`     | yes | super-Gaussian bandpass filter |
| `ta`         | yes | tapered amplifier (Toptica BoosTA pro defaults) |
| `pmeter`     | yes | calibrated power meter |
| `wfs`        | yes | Shack-Hartmann sensor (renders OPD as 3-D iso surface) |
| `polmeter`   | yes | polarisation analyser (Stokes ellipse) |
| `computer`   | yes | data sink (no light interaction) |
| `cable`      | yes | line connecting PC to a sensor |

All others (Mirror, Lens, BS, PBS, HWP, QWP, Polarizer, AOM, EOM,
SLM, Fiber, Isolator, CCD, Detector) exist in **both** Python and
browser.

## Adding a new component

See `CONTRIBUTING.md` § "Adding a new component".
