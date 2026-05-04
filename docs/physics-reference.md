# Physics reference

These are the formulas the code actually evaluates.  All are within the
paraxial approximation unless noted.  References are given where the
choice is non-obvious.

## Ray optics (paraxial)

State `(x, θ)` propagated by ABCD matrices acting on a column vector.
Free-space distance `d`:
```
M_free = [[1, d], [0, 1]]
```
Thin lens of focal length `f`:
```
M_lens = [[1, 0], [-1/f, 1]]
```
Curved-mirror radius `R` ⇒ effective lens with `f = R/2`.

## Gaussian beam (q-parameter)

Complex parameter
```
1/q(z) = 1/R(z) − iλ / (π n w(z)²)
```
Free-space step: `q(z+d) = q(z) + d`.
Through any ABCD: `q' = (Aq+B)/(Cq+D)`.

Practical limits:
* Far-field divergence: `θ = λ/(π w₀)`
* Lens focal spot: `w_focus = λ f / (π w₀)` (for w₀ at the lens)
* Diffraction limit at full aperture fill: `w_focus = λ/(π NA)` (used to
  clamp the focal spot in CCD / caustic when the beam over-fills the
  objective entrance pupil).

## Wave optics (scalar)

2-D field `U(x, y)` on a regular grid of spacing `dx`.
Angular-spectrum free-space step:
```
U(z+Δz) = ifft2(  fft2(U) · exp(i·sqrt(k² − k_x² − k_y²)·Δz)  )
```
Evanescent components (k_x²+k_y² > k²) are dropped.

## Polarisation (Jones)

State is `(E_x, E_y) ∈ ℂ²`.  Stokes:
```
S₀ = |E_x|² + |E_y|²
S₁ = |E_x|² − |E_y|²
S₂ = 2 Re(E_x* E_y)
S₃ = 2 Im(E_x* E_y)        (right-circular > 0)
```
Degree of polarisation: `√(S₁² + S₂² + S₃²) / S₀`.
Azimuth: `ψ = ½ atan2(S₂, S₁)`.
Ellipticity: `χ = ½ asin(S₃ / S₀)`.

## Diffraction grating (SLM blazed)

Sawtooth phase ramp of depth `m·2π` over period `Λ` along x:
Fourier coefficient of order n is `a_n = sinc(m − n)·exp(iπ(m−n))`,
intensity `|a_n|² = sinc²(m − n)`.  Bragg deflection angle:
`θ_n = arcsin(n λ / Λ)`.

Phase-quantisation efficiency loss for `L` levels:
`η_phase = sinc²(π/L)` (Goodman §8.5-21).

## Gaussian beam captured by a circular sensor

Photodiode of radius `R`, beam radius `w(z)`, axial alignment:
```
η_capture = 1 − exp( −2 R² / w² )
```
Used by Detector and (implicitly) by CCD when `autoScale` is on.

## Tapered amplifier (soft-saturation)

Toptica BoosTA pro reference:
```
P_out = P_max · ( 1 − exp(−P_seed / P_sat,seed) )
```
* `P_max` is set by the diode current — user-adjustable (0.1–4 W).
* `P_sat,seed` ≈ a few mW for a 780 nm chip.
* Below the seed threshold the chip emits only ASE noise, modelled as 0.
* Outside the chip's spectral band: only ~2 % residual transmission.

## Bandpass filter (super-Gaussian)

```
T(λ) = T_peak · exp[ −((λ − λ₀) / Δ)^(2k) ]
```
* `Δ = FWHM / 2`.
* `k` (`order`) controls passband shape: 1 = Gaussian, large k → square.

## Faraday isolator (forward, wavelength-dependent)

```
T_fwd(λ) = T_design · exp[ −(λ − λ₀)² / (2σ²) ],   σ = Δ_FWHM / (2√(2 ln 2))
```
Optional 45° polarisation rotation in the Jones basis.

## Fabry-Pérot

```
FSR        = c / (2 n L)
F          = π √r / (1 − r),  r = √(R₁ R₂)
T(δ)       = T_peak / (1 + (4r/(1−r)²)·sin²(δ/2))
T_peak     = (1−R₁)(1−R₂) / (1 − r)²
Δν_FWHM    = FSR / F
```

## Two-mirror cavity stability

```
g_i = 1 − L / (2 f_i)
stable iff   0 ≤ g₁ · g₂ ≤ 1
```

## AOM (Bragg)

```
θ = order · λ · f_RF / v_s
Δν = order · f_RF
```
Ray's `freqOffset` accumulates `order · f_RF` per AOM hit so the
spectrum tab can show shifted lines.

## EOM

Phase modulation depth `m` ⇒ each subsequent ray carries an `eomChain`
entry `{ fMod, depth }`.  At a downstream detector the spectrum tab
expands every entry into a Bessel comb `J_n(depth)²`.

## Atomic absorption (Doppler-broadened)

```
Δν_D = ν₀ · v_p / c       (1/e half-width on intensity)
σ    = Δν_D / √2          (Gaussian σ in intensity profile)
γ    = Γ_natural / 2
α(ν) = n · σ_peak · V(ν, σ, γ) / V(0, σ, γ)
T(ν) = exp(−α(ν) · L)
```
where `σ_peak = 3 λ² / (2π)` is the resonant cross-section.
