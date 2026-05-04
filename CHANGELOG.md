# Changelog

All notable changes to **AMO Experiment Simulator** are recorded here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning is [SemVer](https://semver.org/) — until we tag a stable
release we increment the *minor* per round of work.

## [Unreleased] — playground iteration 2026-04-30 → 2026-05-04

### Fixed
* **SPE photons were flying straight through every component.**  The
  `_tracePhotonPath` ray was being clamped to `pos.y = 6.0` (table-beam
  height) but every component's `worldPlane()` lives at `y = 0` (forced
  by `Component.updateTransform`), so the transverse-aperture check at
  the hit point always saw a 6 cm out-of-plane offset and rejected
  every component as a miss.  Result: photons followed straight-line
  free flight regardless of mirrors / detectors / qCMOS in their path.
  Fix: trace runs in the component plane (y = 0), and the visualisation
  lift is applied uniformly via `_photonGroup.position.y = 6` so all
  photon sprites sit at beam height while the geometry intersection
  uses the real (y = 0) component planes.  Verified with a SPE → 45°
  mirror → qCMOS minimal layout: trace returns `[reflect → mirror,
  absorb → qcmos]` and 66 photon hits accumulate on the qCMOS
  `lastPhotonHits` queue over 4 s at 5 Hz emission rate.
* **SPE photons were Poisson-clumped, not anti-bunched.**  The
  spawn loop used a `_photonCarry` accumulator with a per-frame
  `while (carry >= 1)` drain — at 80 Hz visualisation rate and 60 fps
  rendering, frames frequently emitted 0 or 2 photons in a burst
  (~125 % standard deviation on inter-arrival, i.e. Poisson-like).
  Fix: deterministic per-SPE `_nextEmitTime` clock that advances by
  exactly `1/visRate` seconds per emission.  Verified at 5 Hz: mean
  inter-arrival 199.9 ms (target 200 ms), σ = 17.9 ms (≈ one screen-
  refresh period — purely raster quantisation, not Poisson).  This is
  what a deadtime-limited single-photon source actually produces:
  perfectly periodic.
* **qCMOS photon flashes were sluggish and barely visible.**  The
  inspector canvas redrew every 6 frames (~10 Hz) and the fade time
  constant was 1.5 s, so individual photon arrivals overlapped into
  a steady glow rather than discrete blinks.  Fix: redraw every frame
  (cost is a few dozen tiny circles, negligible), shorten `FADE_TAU_S`
  to 0.45 s, and add a 60-ms "spike halo" so each new photon clearly
  pops on screen.  Verified by sampling canvas brightness at 60 Hz:
  centre-pixel brightness oscillates 22 k → 33 k in lock-step with the
  8 Hz emission rate.

### Changed
* **Single-photon emitter (SPE) no longer emits a continuous laser beam.**
  Previously each SPE was traced as a low-power continuous source so the
  glowing ray-tube extended out from the emitter aperture beneath the
  discrete pink photon sprites — visually confusing because users could
  not distinguish "this source is a CW laser" from "this source is a
  quantum single-photon emitter".  The continuous-source contribution to
  `traceAllRays` has been removed; only the discrete photon sprites are
  drawn now, emitted at exactly even time intervals along the world-axis
  from the emitter aperture.  Detector / qCMOS hits are registered
  photon-by-photon via the per-photon stochastic trace below.
* **Photons now interact with optical components.**  Previously the SPE
  photon sprites flew in straight lines through every component in their
  path — they would happily pass through mirrors, beam splitters,
  detectors, lenses, etc. without reaction.  The new
  `_tracePhotonPath(spe)` helper walks the scene exactly like the main
  ray-tracer but at every split makes a stochastic single-path choice
  (e.g. 95 %-R mirror: `Math.random() < 0.95` → reflect, else transmit)
  and stops on the first absorber hit (detector, screen, qCMOS, ccd,
  beam dump).  The result is a per-photon polyline; each pink sphere
  follows that polyline at 60 cm/s, fading out on absorption or escape.
  Mirror hits use the same one-sided front-face filter as the main
  tracer.  Fibre teleports cause an instantaneous position jump rather
  than a visible segment.

### Added
* **qCMOS dynamic photon-hit visualisation.**  The qCMOS inspector now
  embeds a live canvas (`renderQcmosLiveCanvas`) that, like the CCD
  screen, accumulates a long-term integrated dot field (alpha 0.06,
  persistent) and overlays each individual photon hit as a brief
  crosshair-style flash with a soft halo + bright core, fading out over
  ~1.5 s with an exponential alpha curve.  Photon hits are pushed onto
  the qCMOS's `lastPhotonHits` ring buffer by `_tracePhotonPath` when a
  photon's polyline terminates on a qCMOS face — so the user can watch
  photons "tick in" one at a time at sub-Hz emission rates and see the
  integrated frame build up at MHz rates.  The same canvas is mirrored
  onto the qCMOS body face via `_renderMirroredSensor` so the inspector
  view and the 3-D-scene face stay in sync.

## [Unreleased] — playground iteration 2026-04-30 → 2026-05-03

### Added
* **Single-Photon Emitter** (`spe`) component — quantum-coherent source that
  emits one photon at a time.  Eight commercial-model presets (Quandela e25
  / Prometheus, Sparrow Quantum SP1, Element Six NV-center, Adamas N20,
  ID Quantique ID280, Single Quantum SnSPD-coupled, Quantum Brilliance
  ND-1).  User-tunable photon **wavelength** (400–1700 nm slider with
  live re-tinted emission window) and **emission rate** (1 Hz–1 GHz log
  slider).  Inspector reports photon energy in eV, average optical power,
  g⁽²⁾(0) antibunching, and Hong-Ou-Mandel indistinguishability.  Discrete
  photons are visualised as small additive-blended pink spheres flying
  forward along the emitter's optical axis at a steady visualisation
  velocity (60 cm·s⁻¹), capped at 30 in flight per emitter so high-rate
  sources show a continuous stream rather than swamping the renderer.
  The optical tracer treats the SPE as a low-power continuous source so
  downstream cells / detectors / sensors see the expected photon flux.
* **qCMOS** (`qcmos`) component — sub-electron-read-noise photon-number-
  resolving CMOS imager.  Six commercial-model presets (Hamamatsu ORCA-
  Quest C15550-20UP / 22UP, ORCA-Fusion BT, Andor Marana 4.2B-11,
  Photometrics Kinetix / BSI Express).  Inspector exposes pixel size,
  read noise (with green ✓ when sub-electron → photon-number resolving),
  dark current, peak QE, cooling temperature; live photoelectron-rate
  readout from incident power · QE / hν.  Same hit-accumulation pipeline
  as the regular CCD so analysis tabs that consume detector hits see
  qCMOS data identically.

### Changed
* **Mirror default reflectivity raised from 0.99 to 1.0 (ideal HR).**
  Simple folding-mirror layouts now behave like perfect reflectors with
  no leakage — restores the "Show Suggestion" demo to its original
  28 ray segments / 1.540 mW detector reading.  The lossy real-world
  presets (88–99.9 %) and pedagogical output-coupler presets (50/70/90/
  95/99 %) are still in the mirror dropdown for users who want partial
  mirrors / cavity end-mirrors.
* **Laser linewidth now drives the Spectrum and Resonator analysis tabs.**
  Spectrum: each spectral line is Lorentzian-broadened by the carrier
  laser's `linewidth_kHz` (FWHM), painted as a filled yellow envelope
  with wavelength-tinted centre stems plus a cyan FWHM bracket on the
  strongest peak labelled "Δν = ...".  At default 100 kHz linewidth on
  a ±50 MHz axis the peak is a thin red stem; raising linewidth to
  5 MHz visibly broadens the envelope (332 px → 15 870 px, 48× — exact
  match for Lorentzian width scaling).
  Resonator: a translucent cyan band of width ∝ Δν_laser/FSR is overlaid
  on each cavity mode in the Airy plot, alongside the existing yellow
  Δν_cavity FWHM band.  Right-side readout adds **Δν laser** and
  **ratio** lines that classify the cavity-vs-laser regime as
  "✓ single mode", "within FWHM", "multi-mode", or "✗ broader than FSR".
* **`RAY_INTENSITY_CUTOFF` lowered from 1e-3 mW to 1e-15 mW (1 fW)** so
  single-photon-rate sources stay above the trace cutoff.  At 1 MHz
  emission rate an SPE delivers ~0.2 pW average power — the old cutoff
  silently dropped every SPE ray.  RAY_LIMIT = 60 still bounds the
  worst-case trace depth so the lower cutoff cannot trigger runaway
  splits.

### Added
* **Laser linewidth slider** in the laser inspector.  Logarithmic-scale
  control over Δν from 10 Hz to 100 GHz FWHM.  Default value reflects each
  commercial-model preset's natural linewidth (Toptica DL pro 100 kHz,
  Mephisto NPRO 1 kHz, NKT Koheras &lt;0.1 kHz, Ti:Sapph mode-locked
  ~MHz–GHz).  Stored as `params.linewidth_kHz` so it can drive the
  Spectrum analysis tab and future cavity-locking models.
* **Mirror reflectivity slider** (0–100 %) in the mirror inspector with
  side-by-side **R / T live readout** and per-trace power balance
  (incident / reflected / transmitted).  The tracer now actually splits
  each ray hitting a mirror into the reflected (R) and transmitted (1−R)
  fractions, so partial mirrors / output couplers / 50-50 plates show
  both arms in the live view.  Twelve model presets back-fill the slider:
  five physical Thorlabs/Newport mirrors (88–99.9 %) plus seven
  pedagogical "output coupler" presets at 50/70/90/95/99 % R.
* **Resonator + β-stability analysis tabs verified end-to-end** with a
  test cavity (laser + 99 % HR mirror + 95 % output coupler at L = 20 cm,
  100 mm focal-length lens between).  Numerical readouts match the
  closed-form Fabry-Pérot formulas:
  - Finesse 𝓕 = π√r / (1 − r) = **102.42** (Python: 102.4)
  - FSR = c / 2L = **749.48 MHz** (Python: 749.5 MHz)
  - Δν_FWHM = FSR / 𝓕 = **7.32 MHz** (Python: 7.32 MHz)
  - T_peak = **54.80 %** (Python: 54.80 %)
  - g₁·g₂ = (1 − L/2f₁)(1 − L/2f₂) = **0** (confocal-edge stable)
  Identical to the closed-form Airy + g-factor expressions to within
  numerical precision.

### Added
* **Export CAD button now actually exports.**  Previously it was a stub that
  popped an alert.  Clicking it now opens a small format-picker popover
  anchored to the button with six choices:
    * **STL — binary**     SolidWorks / FreeCAD / Fusion 360 / MeshLab pipelines
    * **STL — ASCII**      same content, human-readable text format
    * **GLB**              binary GLTF, full materials, ideal for Blender / Three.js Editor / Sketchfab / web viewers
    * **GLTF**             text JSON GLTF, human-readable
    * **OBJ**              Wavefront, universal text mesh, geometry only
    * **JSON layout**      abstract component-placement payload (re-importable via `Shift+Load`)
  Picking any option clones the live scene into a clean export root,
  strips transient items (ray segments, beam-cone overlays, fibre / cable
  visualisation lines, sprite labels, the external-model preview
  pedestal) and `userData` back-references that would otherwise create
  circular structures, hands the cleaned root to the matching three.js
  exporter, and downloads the result as `amopy-layout-<timestamp>.<ext>`.
  Click outside the menu or hit `Esc` to dismiss without exporting.
  Verified all six formats produce non-empty files (STL-bin 1.5 MB,
  STL-ASCII 7.8 MB, GLB 1.5 MB, GLTF 2.2 MB, OBJ 5.1 MB, JSON 10 KB on
  the default 37-component demo).

* **Multimode fiber** (`mmfiber`) — paired-coupler with realistic MM-fiber
  specs (Corning OM4/OM5, Thorlabs FG-/FT-/M-series).  Treats core diameter
  as the post-emission waist so downstream beam-quality metrics reflect MM
  loss of spatial coherence.
* **PMT** (`pmt`) — Hamamatsu R928 / R6358 / R7400U / R7600U / H10721 /
  R10699 / ET 9954B presets.  Inspector tracks captured power, photo-
  electron rate (cps), dark count, QE, gain, HV.
* **APD** (`apd`) — Excelitas SPCM-AQRH-14, Hamamatsu C12703-2K /
  S14644, Thorlabs APD410A / APD130A2, Excelitas C30659.  Photon-counting
  vs analogue mode, multiplication factor, dark count.
* **Flip mirror** (`flipmirror`) — Thorlabs FM90 / FM30 / MFF101 / MFF002,
  Newport FM-1AS / 8893-K presets.  IN/OUT toggle re-builds the mesh
  (folded down when out) and the tracer transparently passes light through
  when the mirror is out of beam.
* **Pulse generator** (`pulsegen`) — SRS DG535 / DG645, Quantum Composers
  9520 / 9528+, BNC 575 / 505, Highland T560 presets.  Full delay /
  width / amplitude / repetition-rate controls; channel-timeline mock-up
  on the front panel.
* **Microwave transmitter** (`mwtx`) — signal-generator chassis + horn
  antenna assembly; Anritsu MG3692C / R&S SMA100B / Mini-Circuits ZX95-
  12000+ / custom (Pasternack PE9851 horn) presets.  EIRP readout
  (output dBm + antenna gain), 10 MHz REF lock, atomic-transition cheat
  sheet (Cs 9.1926, Rb 6.835 GHz).
* **Microwave receiver** (`mwrx`) — Anritsu MS2090A / R&S FSW43 /
  Keysight N9020A MXA / Tek RSA306B presets, with a teal spectrum-trace
  display on the chassis face.
* **RF attenuator** (`att`) — Mini-Circuits ZX76-31R5-PP+ / ZX76-15R5-PP+ /
  VAT-10+, HP/Agilent 8494A / 8495A, Aeroflex 4209, Pasternack PE7080
  presets.  Range and step size auto-fill from the model.
* **Calcite prism** (`calcite`) — Thorlabs PCAL-V / RPN10, Newport 05CP /
  03CP, B Halle PR050.10, Karl Lambrecht LCB.  Tracer splits unpolarised
  input into orthogonally-polarised o/e rays at ±half the split angle,
  with full-Jones extinction (10⁵–10⁶ ER).
* **Glan-Thomson polariser** (`gtp`) — Thorlabs GTH10 / GTH10M / GTH5 /
  GL10 / GL10A, B Halle PRG-15, Newport 05GT04AR.16, Karl Lambrecht
  TPM10.  Same projection logic as the regular polariser but with much
  higher extinction (10⁵–10⁶) and lower IL.

### Changed
* **Existing components annotated with commercial-model presets in their
  default-param blocks**, with full preset references documented in the
  source comments:
    * Laser: Toptica DL pro / TA pro / DL 100, M Squared SolsTiS, Coherent
      Mephisto NPRO, Spectra-Physics Tsunami, Sacher TEC-500, NKT Koheras
    * Mirror: Thorlabs PF10-03-P01 / G01 / M01, E02, E03, HR1064, Newport
      10D20BD
    * Lens: Thorlabs LA1257-A / LA1131-B / LA1417-C, AC254-100-A /
      AC254-50-B, Newport SPX022 / KPX076
    * Objective: Olympus UPLSAPO 100×/1.4 / UPLFLN 60×/1.25, Nikon CFI
      Plan Apo 60×/1.4, Zeiss Plan-Apochromat 100×, Mitutoyo Plan Apo
      50×/0.55, Thorlabs N20X-PF
    * BS: Thorlabs CCM1-BS013/M, BSW10R, BSN10, CM1-BS017, Newport
      05BC16NP.2, Edmund 47-029
    * PBS: Thorlabs PBS251 / 252 / 253 / 254, Newport 05FC16PB.4, B Halle
      PCKD-12
    * Polariser: Thorlabs LPVISA / LPVISC050-MP2 / LPNIR050-MP2 /
      LPUV050-MP2, Newport 05P109AR.16, Edmund 86-180
    * HWP: Thorlabs WPH10E-633 / 780 / 1064, WPH10M-1064, WPH05ME-780,
      B Halle RAC4.4
    * QWP: Thorlabs WPQ10E-633 / 780 / 1064, WPQ10M-1064, WPQ05ME-980
    * Filter: Semrock LL01-780-25 / FF01-780/12 / NF03-785E-25,
      Chroma ET780/10x, Edmund 65-217, Thorlabs FBH780-10 / FBH852-10 /
      FBH1064-10
    * EOM: Thorlabs EO-PM-NR-C1 / EO-AM-NR-C1, ConOptics 350-160 /
      M270, Quantum Composers QC-EO, New Focus 4002, QioptiQ LM 0202 P5W
    * SLM: Hamamatsu X15213 / X10468, Holoeye PLUTO-2.1 / LETO-3,
      Boulder NIR512, Meadowlark XY-series
    * Fiber: Corning SMF-28 ULL, Thorlabs HI1060 / HI780 / HI630, Corning
      HI1060, Thorlabs P3-780PM-FC / P3-1550PM-FC
    * Detector: Thorlabs DET10A2 / DET100A2 / DET36A2 / DET08CFC,
      Hamamatsu S5973-02 / G12180, Newport 818-BB-21
    * CCD: Andor iKon-M 934 / Zyla 4.2 PLUS / iXon Ultra 897 EM, Princeton
      PIXIS 1024, Hamamatsu Orca-Flash 4.0, FLIR Blackfly S, Basler ace
    * WFS: Thorlabs WFS150C-7AR / WFS40-7AR / WFS31-7AR, Imagine Optic
      HASO 4 First / HASO R-FLEX, Phasics SID4
    * Pol Analyser: Thorlabs PAX1000IR1 / PAX1000VIS / PAX1000IR2 /
      PAX5710, Schaefter+Kirchhoff SK010PA
    * Power Meter: Thorlabs PM100D + S130C / S121C / S132C / S401C,
      Coherent LabMax-TOP + OP-2 VIS, Newport 1936-R + 818-IG, Ophir
      Vega + 3A-IS-V1
* **Live model-preset dropdowns** added to laser, lens, BS, PBS, polariser,
  HWP, QWP inspectors so the user can switch the model with one click and
  have related spec fields (λ-range, focal length, extinction ratio, etc.)
  back-fill from the chosen preset.
* **Model Library upload size limit** raised to 500 MB with a warning
  toast for files above 100 MB.

### Added
* **Acousto-Optic Deflector** (`aod`) — fast Bragg-cell beam steerer with
  six commercial-model presets (AA DTSXY-400, AA DTSX-400-633,
  IntraAction ATD-1503DA2, IntraAction ASR-1503X, Isomet 1205C-2,
  G&H 4280-1).  Tracer applies frequency-dependent deflection
  θ = λ·f_RF/v_s where the user-tuned `currentRF_MHz` can sweep across
  the device's bandwidth (35–100 MHz typical).  Inspector reports
  derived θ_Bragg, transit time τ = aperture/v_s, resolvable spots N ≈
  BW·τ.  Mesh: TeO₂-tinted crystal block with green "scan-axis" stripe
  on top to distinguish from the AOM.
* **Iris diaphragm** (`iris`) — variable-aperture stop with five model
  presets (Thorlabs SM1D12 / ID12 / ID25, Newport M-IDA-12, Edmund
  53-915).  Tracer blocks rays whose transverse offset exceeds
  `currentAperture_mm/2`; passes the rest unchanged.  Mesh is a metal
  ring whose inner radius follows the aperture slider live (component
  is rebuilt when the slider moves).  Inspector tracks last-transmitted
  / last-blocked power so the user can see the iris in action.
* **Fiber EOM** (`fibereom`) — fiber-coupled LiNbO₃ Mach-Zehnder
  modulator with seven commercial-model presets (iXblue MX-LN-10/40,
  iXblue MPZ-LN-10, Thorlabs LN03S-FC / LN05S-FC, Eospace AX-0MSS-40,
  Photline NIR-MX-LN-20).  Behaves like a regular `fiber` (paired by
  `pairId`) but additionally imprints sidebands at f_mod with the
  user-set depth via the same `eomChain` that the free-space EOM uses.
  Insertion loss is applied as a separate scalar.  Inspector exposes
  bandwidth / Vπ / IL / depth / fMod for each preset.
* **Optical splitter** (`splitter`) — N×M star coupler with both port
  counts user-selectable from {1,2,4,6,8} (outputs ≥ 2).  Tracer divides
  each input ray equally among the M output ports, applying the user-
  set excess `insertionLoss_dB`.  Output rays fan out at small angles
  (±~3° per port) so the user can visually distinguish the M tap arms.
  Mesh has visible input + output pigtail sleeves whose count tracks
  the inspector dropdowns; an `_refreshComponentsOfType('splitter')`
  rebuilds the mesh when the user changes either count.
* **Local Oscillator** (`lo`) — RF / microwave source with five model
  presets (SRS SG386, R&S SMA100B, Anapico APMS22G, Mini-Circuits
  ZX95-450W+, Keysight E8257D PSG).  No optical interaction; just a
  rich inspector with frequency / output-power / 10-MHz-REF-lock
  controls + a CanvasTexture front-panel display painted live by
  `_loRefresh`.
* **Phase Shifter** (`phaseshifter`) — six commercial-model presets
  (Mini-Circuits JSPHS-150 / JSPHS-2484, Pulsar PHS-DC, Marki MPS-2-09,
  Pasternack PE82P5000, ARRA 5400).  Mesh has a phase knob whose
  pointer position follows `phaseShift_deg` (live update via
  `_phaseShifterRefresh`).  Inspector exposes phase 0–360°, IL,
  frequency range.
* **RF Mixer** (`mixer`) — six model presets (Mini-Circuits ZP-3+,
  ZX05-1+, ZAD-1, Marki M1-0008LP, M2-0050, AD HMC129LP4).  Mesh is a
  small black puck with three SMA ports (RF, LO, IF) and an X-cross
  marker on top.  Inspector covers conversion loss, LO drive level,
  isolation, RF/LO/IF frequency ranges.
* **Servo Amplifier** (`servo`) — six commercial-model presets (Toptica
  FALC pro / DigiLock 110, New Focus LB1005, Vescent SLICE-FPGA, SRS
  SR560, Thorlabs PID520).  Inspector covers bandwidth, P gain, I
  corner, output range, and an ENGAGE checkbox that lights a green LED
  on the chassis when the lock is closed.
* **Lock-in Amplifier** (`lockin`) — five commercial-model presets
  (SRS SR830 / SR860, Zurich Instruments MFLI / UHFLI, Anfatec
  eLockIn 203).  Inspector exposes reference frequency (log-scale
  slider 1 mHz – 100 MHz), time constant (log slider 10 µs – 1 ks),
  sensitivity, phase, and filter slope (6/12/18/24 dB/oct).  Mesh has
  a CanvasTexture display that mocks up the X / Y / R / θ readout.

### Changed
* **Model Library upload size limit raised again, and a > 100 MB warning
  added.**  See task 1 of this session.

### Added
* **Atomic clock** (`atomicclock`) component — frequency-reference benchtop /
  chip-scale instrument for distributing a stable 10 MHz signal to AWGs and
  oscilloscopes.  Five commercial-model presets back-fill the spec fields:
    Microchip CSAC SA.45s   chip-scale Cs · 3×10⁻¹⁰ @ 1 s · 16 cm³ · 120 mW
    Microchip MAC-SA5X      Rb            · 3×10⁻¹² @ 1 s · 51×51×17 mm
    SRS PRS10               Rb            · 2×10⁻¹¹ @ 1 s · 0.5U rack · 24 W
    Microsemi 5071A         Cs beam       · 5×10⁻¹² @ 1 s · 3U rack · 30 W
    iMaser 3000             H-maser       · 1×10⁻¹³ @ 1 s · half-rack · 200 W
  Mesh chassis size adapts (chip-scale presets get a tiny 4.5×2×4 cm box,
  rack instruments get 12×4.5×5.5 cm) and a CanvasTexture front panel
  shows the locked frequency.  Inspector lets the user pick the model,
  set output frequency / Allan dev / power, and toggle output / lock state;
  the front-panel display tints cyan when locked, amber when warming up,
  and the LOCK LED tracks both flags.  No optical interaction — early-
  skipped in the tracer like the scope, AWG, computer, and cable.
* **Ion pump** (`ionpump`) component — sputter-ion UHV pump.  Seven
  commercial-model presets:
    Agilent VacIon Plus 20    20 L/s  · 4×10⁻¹¹ Torr UHV · diode
    Agilent VacIon Plus 55    55 L/s  · 1×10⁻¹¹ Torr UHV · diode
    Agilent VacIon Plus 75    75 L/s  · 1×10⁻¹¹ Torr UHV · StarCell
    Agilent VacIon Plus 150  150 L/s  · 4×10⁻¹⁰ Torr UHV · StarCell
    Agilent VacIon Plus 300  300 L/s  · 4×10⁻¹⁰ Torr UHV · StarCell
    Gamma NEXTorr Z 100      100 L/s ion + 200 L/s NEG · 1×10⁻¹⁰ Torr
    Gamma TiTan 600          600 L/s  · 1×10⁻¹¹ Torr UHV · diode
  Mesh scales with pump speed (∛speed)·5.5 cm steel can with a CF flange
  on top, magnet blocks on the sides (single block for NEXTorr's combined
  ion + NEG geometry, two blocks for diode / StarCell), CF bolt heads on
  the flange ring, HV cable port on the side, and a status LED that lights
  red when HV is on.  Inspector controls pump speed / HV / chamber pressure
  (log-scale slider 10⁻¹² to 10⁻³ Torr) plus a HV-on toggle.  Also no
  optical interaction.

### Changed
* **AOM significantly upgraded** with a proper 3-D mesh (transparent crystal
  windows on each face with material-matched tint — TeO₂ pale violet,
  fused silica pale blue, PbMoO₄ warm yellow — gold-plated piezo
  transducer on top with a centred solder pad, gold SMA RF input on the
  side, aluminium cooling fins on the back) and seven commercial-model
  presets (G&H 3080-125 fused silica, AA MT80-A1.5-IR / MT110-B50 /
  MT200-B100 TeO₂, Brimrose TEM-110 PbMoO₄, IntraAction ASM-802B8 large-
  aperture, NEOS 23080).  Defaults match real lab AOMs.  Picking a preset
  back-fills f_RF / sound velocity / crystal material / aperture /
  wavelength range / RF power / rise time, and rebuilds the mesh so the
  crystal window tint reflects the new material.  The inspector now shows
  derived live quantities — frequency shift Δν, Bragg angle θ, rise time
  τ ≈ aperture / v_s — and warns if the user's laser wavelength falls
  outside the AOM's design range.

* **Model Library upload size limit raised from 50 MB to 500 MB** with a
  warning toast for files larger than 100 MB (full-resolution SolidWorks
  / Fusion 360 STL exports often exceed the previous limit but parse
  fine in a few seconds).

### Added — rectangular borosilicate
  glass cuvette with 1 : 1 : 3 short × short × long aspect ratio (defaults
  6 cm × 2 cm × 2 cm), long axis along the optical path.  Implements the same
  Doppler-broadened Voigt absorption that `amopy.AtomicVaporCell` uses, with
  Cs D1 (894.59 nm) + D2 (852.35 nm) lines, natural linewidths from Steck
  rev. 2.2.1, and number density derived from the Steck vapor-pressure
  equations:
    log₁₀(P_Pa) = 7.592 − 3999/T   (T < 301.59 K, solid)
    log₁₀(P_Pa) = 7.046 − 3830/T   (T ≥ 301.59 K, liquid)
  Doppler FWHM Δν_D = ν₀ √(8 k_B T ln 2 / m c²).
  Inspector lets the user dial temperature (−20…250 °C), cell length
  (1…20 cm), and either auto-derive density from temperature OR manually
  override (log-scale slider 10⁶…10¹⁶ /cm³); live readout shows
  equilibrium n(T), Doppler FWHM, natural Γ/2π for both lines, and the
  actual transmission % / OD at the wavelength of the most-recent ray
  with its detuning from the nearest Cs line in MHz.  Pseudo-Voigt
  evaluated via Thompson-Cox-Hastings (1987) so the JS and Python
  pipelines agree to ≪1%.  Verified on resonance: at 50 °C / 6 cm cell
  the simulator reports ≈24% transmission at 852.347 nm (≈75% absorbed),
  matching the Steck physics.
* **Slave laser** (`slave`) component — injection-locked diode laser source.
  Only emits when seeded above the user-set threshold; output power is set
  by the diode current (50–1000 mW slider, default 200 mW for Sacher
  VertiLight-class hardware), output wavelength is locked to the seed.
  Output is a fresh ray queued from the slave's hit point along its
  optical axis with intensity = `outputPower_mW`, λ = seed.wavelength,
  jones state preserved.  Tracer fires the slave at most once per retrace
  (`_seededThisTrace` guard) so multiple seeds don't accumulate fake
  output.  Status LED on the chassis turns green when locked, dark when
  unseeded; inspector readout shows live seed power received, threshold,
  and lock state (🟢 LOCKED / 🟡 UNSEEDED / ⚫ OUTPUT OFF).  Verified
  with chained pipeline `laser(852.347 nm, 10 mW) → vaporcell(50 °C) →
  slave → detector`: detector reads 200 mW (slave's output power, with
  λ locked to laser's 852.347 nm), and removing the master leaves the
  slave dark with detector at 0 mW.
* **Oscilloscope** (`scope`) component — Tek MSO-style benchtop scope with
  series presets for 3 MDO / 4 MSO / 5 Series B MSO / 6 Series B MSO
  (auto-fills bandwidth, sample rate, ADC bits, channel count).  Live
  multi-channel screen rendered to a CanvasTexture on the chassis face
  and mirrored to both the inspector and the connected PC's monitor.
  Adjustable bandwidth (0.1–12 GHz), sample rate (0.5–50 GS/s),
  ADC bits (8–16), channel count (1–8 FlexChannel), time/div, V/div,
  per-channel enable + waveform style toggles.
* **Arbitrary Waveform Generator** (`awg`) component — Tek
  AWG70000B-series source with model presets for AWG70001B
  (1 ch · 50 GS/s · 10-bit · 20 GHz BW) and AWG70002B
  (2 ch · 25 GS/s · 10-bit · 20 GHz BW).  Waveform shape
  (sine / square / ramp / Gaussian / pulse / noise),
  frequency (1 kHz – 20 GHz), amplitude (50 – 1000 mVp-p),
  offset, phase, duty cycle.  Live preview painted onto the chassis
  display and inspector preview canvas using a shared painter, so the
  3-D screen and inspector stay in sync.  Output ON/OFF toggles a red
  LED on the front panel.  Cable connections to AOM / EOM / scope are
  surfaced in the inspector ("↪ Driving:") for documentation, even
  though the optical tracer is unaffected.
* **Test Equipment palette group** containing the new Scope and AWG
  buttons.

### Changed
* **Model Library workflow rebuilt around selectable list entries.**  Instead
  of a one-shot pending-model + dropdown-then-Apply pattern, every uploaded
  3-D file now becomes a persistent, palette-style item in the right-side
  Model Library list.  Clicking an item:
  1. **selects** it (accent-green border, like a selected palette button),
  2. **shows a 3-D preview** of the model on a glowing accent pedestal at
     a fixed off-grid slot (south of table 1) — visible in both the 2-D
     top-down and 3-D angled views, with a `PREVIEW: <filename>` sprite
     label, and
  3. **swaps the right-panel inspector** into external-model mode, where
     the user picks which component type the model should replace from a
     full-list dropdown, then hits Apply / Revert / Remove.
  External-model selection is mutually exclusive with regular component
  selection: clicking a component clears the preview pedestal and switches
  the inspector back to component-mode (and vice versa), so the right
  panel is always in exactly one mode.  Multiple uploads can live in the
  library simultaneously and each can be applied to a different type;
  re-applying an external model to a new type automatically reverts the
  previous one.  The internal storage moved from `customModels: Map<type,
  entry>` to `externalModels: Map<id, entry>` keyed by an auto-incrementing
  id, with `assignedType` now a per-entry property.
* **Model Library file picker accepts OBJ / PLY / 3MF in addition to
  STL / GLB / GLTF.**  All five triangle-mesh formats are parsed
  entirely client-side via three.js's bundled loaders, so they work
  identically from `file://`, a local dev server, and GitHub Pages.
  Drop-zone help text and `<input accept=…>` updated to advertise
  the wider list.
* **Better diagnostics for failed model uploads.**  The previous
  pipeline only said "Could not load X" in a toast and gave no console
  output, which made debugging on GitHub Pages effectively impossible.
  `loadModelFile()` now logs the underlying error to the JS console
  via `console.error` AND surfaces it in the toast, refuses files
  larger than 50 MB up-front, validates that the parsed geometry
  contains vertices, and prints a clear "convert via FreeCAD / Fusion 360 /
  SolidWorks first" message for parametric CAD formats (.step, .stp,
  .iges, .igs, .fcstd, .sldprt, .sldasm, .ipt, .iam, .x_t, .x_b, .sat,
  .jt, .prt) instead of dropping them silently.

### Added
* **Bandpass Filter** (`filter`) component — super-Gaussian transmission
  T(λ) = T_peak · exp(−((λ−λ₀)/Δ)^(2k)); 3-D dichroic glass tint follows
  centerNm.
* **Optical Isolator** (`isolator`) component — Faraday isolator modelled
  on Thorlabs IO-3D-780-VLP; optional 45° polarisation rotation.
* **Tapered Amplifier** (`ta`) — Toptica BoosTA pro reference; soft-
  saturation P_out = P_max·(1 − exp(−P_seed/P_sat,seed)); output power
  slider 100–4000 mW.
* **Power Meter** (`pmeter`) — calibrated head with wavelength response;
  big LCD readout, bar graph; auto W/mW/µW unit switching.
* **Phase-only SLM** (`slm`) — LCoS with flat / grating / lens / vortex
  patterns; multi-order grating with sinc²(m−n) Fourier weights;
  CanvasTexture renders the loaded pattern on the panel.
* **Wavefront Sensor** (`wfs`) — Shack-Hartmann; renders the OPD as a 3-D
  isometric surface (viridis cmap) with PV / RMS readout.
* **CCD camera** (`ccd`) — analytic Gaussian heatmap; X/Y intensity
  profiles with 1/e² markers; spot diameter + spot area.
* **Polarisation Analyser** (`polmeter`) — Stokes ellipse trace with
  azimuth/ellipticity readout.
* **Computer + Cable** (`computer`, `cable`) — laptop 3-D model; cables
  carry sensor readouts to the PC's mirrored inspector.
* **Phase-only SLM Python class** (`amopy.components.PhaseSLM`).
* **CCD Python class** (`amopy.components.CCD`).
* **Beam Probe** (header button) — interactive cursor that prints λ, I,
  w(z), Δν, path length when hovered over any ray segment.
* **Undo / Redo** (Ctrl+Z / Ctrl+Shift+Z) with 100-step history stack;
  debounced for slider drags.
* **Save / Load** — localStorage single slot + Shift-click JSON
  download/upload.
* **Light theme** with floor disc hidden and shadow-free overlays.
* **Theme switcher** in header (persisted to `localStorage('amopy_theme')`).
* **Multi-table support** — `Add Table` button; tables drag as groups.
* **Group-drag for tables** — components on a moved table follow.
* **Beam-cone visualisation** — converging cone + focal-spot glow +
  diverging cone for every objective / lens.
* **Six analysis tabs** — Spectrum, Target Frequencies, β Stability,
  Resonator (Airy), w(z) Beam Caustic, 3-D View — all wired to live data.
* **Model Library** — drop GLB / GLTF / STL files to override the 3-D
  mesh of any component type.

### Changed
* **Ray rendering switched from `THREE.Line` to nested glowing cylinders.**
  WebGL silently clamps `linewidth` to 1 px on every desktop browser, so
  the old line rendering produced rays that were effectively invisible
  on small canvases (the user reported "雷射光呈現不出來").  Each ray
  is now drawn as three nested additive-blended cylinders — outer
  wavelength halo (5.5 mm), middle wavelength tube (2.8 mm), and a
  bright white-tinted core (1.3 mm) — which looks like a real laser
  beam at any zoom and is impossible to miss.
* **Per-frame allocation churn removed from ray rendering.**  The three
  cylinder geometries are now module-level singletons (unit length,
  `scale.y = segLen`); `clearRayGroup` skips disposing them every
  retrace.  Slider drags no longer re-upload vertex buffers to the GPU
  ~60 times per second — the perceptual stuttering during interaction
  is gone.
* **`RAY_LENGTH` raised from 200 cm to 400 cm.**  Any unhit ray on a
  two-table demo (longest single segment is currently ~25 cm) now has
  comfortable headroom to reach the rightmost diagnostic without being
  clipped early.

### Fixed
* **Objective tracer case threw `comp.worldAxis is not a function`.**
  The objective branch was passing a fake comp object built with
  `{...c, params: {...}}` to `thinLensBend`.  Object spread copies own
  enumerable fields but NOT prototype methods, so the fake object
  lost `worldAxis()` / `worldNormal()`.  `thinLensBend` then crashed
  inside the `requestAnimationFrame` callback, killing the entire
  retrace pipeline silently — every ray, every cone, every stat
  disappeared the moment the main beam first reached the objective.
  Latent for a long time because the SLM's reflective surface bounced
  the main beam back toward the laser, so the trace never reached the
  objective in the demo.  Once the SLM was removed, this bug surfaced
  as "雷射光呈現不出來".  Fixed by passing `c` directly to
  `thinLensBend` (objective already has `params.focalLength`, so the
  override was never needed).
* **Show Suggestion BS / mirror angle convention.**  Three.js right-handed
  `applyAxisAngle((0,1,0), α)` rotates `(-1,0,0)` to `(-cos α, 0, +sin α)`,
  so a BS at `+π/4` reflects a +X-going ray to **SOUTH**, not NORTH.
  Splitters in `loadDemo()` are now at `-π/4`, which actually sends the
  reflected arms NORTH.  Folding mirrors that catch those NORTH arms are
  at `+3π/4` (NOT `-π/4`): the mirror is one-sided in the tracer
  (`denom < 0` only), so its reflective normal must face **toward** the
  incoming NORTH-going beam (worldNormal SE), not away (NW).  At `-π/4`
  the mirror sees a back-face hit and the tracer rejects the ray, which
  is why the user reported "laser doesn't show up — the reflected arms
  sailed past the mirrors and exited the table.  Section 6 of
  `SESSION_HANDOFF.md` documents the asymmetry with a numpy verification
  snippet.
* **Show Suggestion main beam reaches every downstream component.**  The
  SLM was placed at `ry=0` on the main path, so its reflective surface
  (`worldNormal=(-1,0,0)`) bounced the beam straight back toward the
  laser — BS₄, the objective, and CCD₁ were never illuminated.  The SLM
  has been removed from the demo; its component type remains in the
  palette for users who add it themselves at the appropriate fold angle.
* `OpticalSystem.propagate_ray` / `propagate_gaussian` mis-aligned the
  zip when the source ray started past some elements.
* `OpticalIsolator.apply_jones` — operator-precedence bug
  `10**(-x)**0.5` now correctly parenthesised.
* `AOM.apply_wavefront` was wrapping the linear phase ramp through
  `np.angle(exp(1j·…))`.
* `EOM.apply_gaussian` was multiplying the q-parameter by `exp(iφ)`,
  corrupting the Gaussian state.
* `AtomicVaporCell.absorption_profile` σ conversion (`/√2` not `/√(2 ln 2)`).
* `Ray` now carries `intensity` so `Aperture` can mark blocked rays.
* `bessel_j` / `voigt_profile` fall-backs use `np.trapezoid` (numpy 2.x)
  with a `np.trapz` fallback.
* Mirror 3-D mesh: reflective glass now on the FRONT (-X) face; mount
  frame and adjustment knobs are on the BACK (+X) face.
* w(z) caustic bottom contour was using `s.w_m` instead of
  `wTransform(s.w_m)` — bottom envelope was missing under the sqrt
  compression.
* CCD canvas always uses dark background (was reading `--analysis-bg`).
* Tab-bar active text was `#fff`, invisible in light theme — now `var(--fg)`.
* Header logo "IAMS YC LAB" was hard-coded `#fff` — now `var(--fg)`.
* CSS Grid columns (palette / inspector / canvas-area) all gained
  `min-height: 0` so internal `overflow-y: auto` actually works (could
  not scroll palette after CCD selected).
* Spacing slider for boards was buggy and removed; replaced by
  group-drag.
* `numpy.trapz` → `np.trapezoid` deprecation guard.
* Example `03_polarization_qwp.py` Unicode crash on Windows console
  (`safe_print` ASCII fallback).
* All Show-Suggestion BS / mirror angles checked: every reflected arm
  now actually hits its sensor; no component leaves the table.

### Changed
* **#ID label format**: `#1 LASER` everywhere (was `LASER #1`).
* `_id` and `_tableSeq` counters reset on Show Suggestion / Clear All.
* Save action documents itself: single-slot, overwrites, ~few kB.
* Detector now models a finite aperture; reads real captured power
  (mW with unit auto-switch).
* CCD inspector grew X / Y profile plots with 1/e² width markers and a
  full numerical readout (w_x, w_y, spot Ø, spot area, peak irradiance,
  total power, path z, ray hits).
* Show Suggestion redesign: two tables, every component sees light,
  every cable feeds the PC monitor; computer sits on Table 2.
* Project name (PyPI) renamed from `amopy` to `amo-experiment-simulator`.
  Importable name is still `amopy` for backwards compatibility with
  examples and tests.

### Removed
* Stale `Board` class and `boards[]` array (was a smaller breadboard on
  top of a table — replaced by drag-grouped tables).
* "Glow" / bloom post-processing toggle (visual noise).
* `Spacing` slider for boards (functionality replaced).

## [0.1.0] — 2026-04-28 (initial release)

* Initial Python package `amopy` with three physics layers (ray tracing,
  Gaussian beam, scalar wave optics).
* 12 component types: Mirror, FlatMirror, CurvedMirror, ThinLens,
  BeamSplitter, Aperture, HWP, QWP, LinearPolarizer,
  PolarizingBeamSplitter, AOM, EOM, FabryPerotCavity, AtomicVaporCell,
  OpticalFiber, OpticalIsolator.
* 33 pytest tests.
* 7 examples producing PNG figures.
* Initial browser playground (`playground/index.html`) with Three.js
  scene, drag-and-drop palette, basic optical-table layout.
