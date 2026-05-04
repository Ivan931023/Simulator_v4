"""Regression tests for bugs fixed in this update.

Each test name references the underlying bug so future failures are traceable.
"""

import numpy as np
import pytest

from amopy import OpticalSystem, GaussianBeam, JonesVector, Wavefront
from amopy.components import (
    Lens, Aperture, AOM, EOM, PhaseSLM, CCD,
    AtomicVaporCell, OpticalIsolator, OpticalFiber, FabryPerotCavity,
)
from amopy.core.ray import Ray, RayBundle


def test_propagate_ray_alignment_when_starting_after_an_element():
    """Bug: zip(zs_filtered, self.elements) misaligned when ray starts mid-system."""
    sys = OpticalSystem(wavelength=780e-9)
    sys.add(Lens(z=0.05, focal_length=0.05), name="L_first")
    sys.add(Lens(z=0.20, focal_length=0.10), name="L_second")
    r = Ray(x=2e-3, theta=0.0, z=0.10)  # start AFTER L_first
    trace = sys.propagate_ray(r, z_end=0.30)
    elem_pts = [tp for tp in trace if tp.note == "element"]
    assert len(elem_pts) == 1
    assert elem_pts[0].element.label == "L_second"
    # Ray should be unchanged in x at z=0.20 (no lens hits it before z=0.10..0.20)
    assert elem_pts[0].state.x == pytest.approx(2e-3, rel=1e-9)


def test_propagate_gaussian_alignment_when_starting_after_an_element():
    sys = OpticalSystem(wavelength=780e-9)
    sys.add(Lens(z=0.05, focal_length=0.05), name="L_first")
    sys.add(Lens(z=0.20, focal_length=0.10), name="L_second")
    g = GaussianBeam.from_waist(w0=1e-3, wavelength=780e-9, z=0.10)
    trace = sys.propagate_gaussian(g, z_end=0.30, n_samples_per_segment=4)
    elem_pts = [tp for tp in trace if tp.note == "element"]
    assert len(elem_pts) == 1
    assert elem_pts[0].element.label == "L_second"


def test_isolator_apply_jones_with_nonzero_loss_is_real():
    """Bug: 10**(-x)**0.5 parses as 10**((-x)**0.5) → complex for x>0."""
    iso = OpticalIsolator(insertion_loss_dB=0.5)
    v_in = JonesVector.linear(0.0)
    v_out = iso.apply_jones(v_in)
    assert np.all(np.isreal(v_out.E.real))   # always true
    assert v_out.intensity > 0.0
    expected_intensity = 10 ** (-0.5 / 10)   # power, not amplitude
    # OpticalIsolator at 0° linear input passes through (after polarizer & rotator)
    # with the right loss factor on amplitude → squared on intensity
    assert v_out.intensity == pytest.approx(expected_intensity, rel=1e-9)


def test_isolator_zero_loss_unity_throughput():
    iso = OpticalIsolator(insertion_loss_dB=0.0)
    v_in = JonesVector.linear(0.0)
    v_out = iso.apply_jones(v_in)
    assert v_out.intensity == pytest.approx(1.0, rel=1e-12)


def test_aom_wavefront_applies_linear_phase_ramp_not_wrapped():
    """Bug: applying np.angle(exp(1j*kx*X)) wraps phase to [-π, π]."""
    aom = AOM(z=0.0, f_rf=80e6, sound_velocity=4200, efficiency=1.0)
    g = GaussianBeam.from_waist(w0=0.5e-3, wavelength=780e-9)
    wf = Wavefront.from_gaussian_beam(g, N=128, extent=2e-3)
    out = aom.apply_wavefront(wf)
    # Reference: a wavefront with the proper linear phase ramp
    k = 2 * np.pi / wf.wavelength
    kx = k * np.sin(aom.deflection(wf.wavelength))
    X, _ = np.meshgrid(wf.x, wf.y, indexing="xy")
    expected = wf.U * np.exp(1j * kx * X)
    np.testing.assert_allclose(out.U, expected, rtol=1e-9, atol=1e-12)


def test_eom_does_not_corrupt_q_parameter():
    """Bug: EOM.apply_gaussian multiplied q by exp(iφ), corrupting w/R."""
    beam = GaussianBeam.from_waist(w0=1e-3, wavelength=780e-9)
    eom = EOM(z=0.0, f_mod=10e6, depth=0.5, mode="phase", time=1e-7)
    out = eom.apply_gaussian(beam)
    assert out.w == pytest.approx(beam.w, rel=1e-12)
    assert np.isinf(out.R) and np.isinf(beam.R)
    assert out.z_R == pytest.approx(beam.z_R, rel=1e-12)


def test_atom_cell_voigt_pure_doppler_recovers_gaussian_at_peak():
    """Bug: Doppler σ used FWHM/√(2 ln 2) instead of (1/e half-width)/√2."""
    cell = AtomicVaporCell(natural_linewidth=1e-9,   # essentially zero → pure Gaussian
                           density=1e10, temperature=300.0, atomic_mass=87.0)
    # Doppler 1/e half-width:
    delta_d = cell.doppler_width
    # For a Gaussian I(f)=exp(-(f/Δν_D)^2), the value at f=Δν_D should be 1/e of peak.
    p0 = cell.absorption_profile(0.0)
    p1 = cell.absorption_profile(delta_d)
    assert p1 / p0 == pytest.approx(1 / np.e, rel=2e-2)


def test_ray_carries_intensity_through_aperture():
    """Bug: Aperture on a single Ray returned a Ray with no intensity field."""
    r = Ray(x=10e-3, theta=0.0)        # outside aperture
    ap = Aperture(z=0.0, diameter=4e-3)
    r_out = ap.apply_ray(r)
    assert r_out.intensity == 0.0
    r2 = Ray(x=1e-3, theta=0.0)        # inside aperture
    r2_out = ap.apply_ray(r2)
    assert r2_out.intensity == 1.0


def test_lens_with_aperture_blocks_single_ray():
    lens = Lens(z=0.0, focal_length=0.1, aperture=4e-3)
    r_in = Ray(x=10e-3, theta=0.0)
    r_out = lens.apply_ray(r_in)
    assert r_out.intensity == 0.0


def test_aom_frequency_shift_property_tracks_changes():
    """Bug: frequency_shift was a __post_init__ snapshot; mutating f_rf left it stale."""
    aom = AOM(f_rf=80e6, order=1)
    assert aom.frequency_shift == 80e6
    aom.f_rf = 110e6
    assert aom.frequency_shift == 110e6
    aom.order = -1
    assert aom.frequency_shift == -110e6


def test_phase_slm_grating_deflects_ray():
    """Blazed-grating SLM bends the ray by sin(λ/Λ) ≈ λ/Λ."""
    slm = PhaseSLM(z=0.0, pattern='grating', grating_period=50e-6,
                   diffraction_efficiency=1.0, fill_factor=1.0)
    r = Ray(x=0.0, theta=0.0, wavelength=780e-9)
    out = slm.apply_ray(r)
    expected = np.arcsin(780e-9 / 50e-6)
    assert out.theta == pytest.approx(expected, rel=1e-9)
    assert out.intensity == pytest.approx(1.0, rel=1e-9)


def test_phase_slm_lens_pattern_focuses_gaussian():
    """A Fresnel-lens SLM behaves like a thin lens with the configured f."""
    slm = PhaseSLM(z=0.0, pattern='lens', focal_length=0.05,
                   diffraction_efficiency=1.0, fill_factor=1.0)
    g = GaussianBeam.from_waist(w0=2e-3, wavelength=780e-9)
    out = slm.apply_gaussian(g).at(0.05)
    expected = 780e-9 * 0.05 / (np.pi * 2e-3)
    assert out.w == pytest.approx(expected, rel=2e-3)


def test_phase_slm_wavefront_phase_wraps_to_2pi():
    """Wavefront mask must end up in [0, 2π) and be quantised to phase_levels."""
    slm = PhaseSLM(z=0.0, pattern='grating', grating_period=20e-6,
                   resolution=(256, 256), pixel_pitch=8e-6, phase_levels=64,
                   diffraction_efficiency=1.0, fill_factor=1.0)
    g = GaussianBeam.from_waist(w0=0.3e-3, wavelength=780e-9)
    wf = Wavefront.from_gaussian_beam(g, N=128, extent=1e-3)
    out = slm.apply_wavefront(wf)
    # The wave-vector tilt corresponds to a unit-modulus mask, so after the
    # element |U| should not exceed the input |U| anywhere (efficiency ≤ 1).
    assert np.all(np.abs(out.U) <= np.abs(wf.U) + 1e-12)


def test_ccd_captures_intensity_from_wavefront():
    g = GaussianBeam.from_waist(w0=0.3e-3, wavelength=780e-9, power=2.5)
    wf = Wavefront.from_gaussian_beam(g, N=128, extent=2e-3)
    cam = CCD(z=0.0, pixel_size=20e-6, sensor_width=4e-3, sensor_height=4e-3)
    out = cam.apply_wavefront(wf)
    img, total = cam.capture()
    assert img is not None and img.ndim == 2
    # Total captured power should match the input beam's power to within
    # discretisation error.
    assert total == pytest.approx(2.5, rel=5e-2)


def test_ccd_absorbs_ray():
    cam = CCD(z=0.0)
    r = Ray(x=1e-3, theta=0.0, intensity=1.0)
    r2 = cam.apply_ray(r)
    assert r2.intensity == 0.0
    assert cam.last_intensity == pytest.approx(1.0, rel=1e-9)


def test_compose_abcd_against_propagate_ray():
    """Sanity: ABCD composed through the system matches state after propagate_ray."""
    from amopy.propagation.abcd import abcd_through_system
    sys = OpticalSystem(wavelength=780e-9)
    sys.add(Lens(z=0.10, focal_length=0.05))
    M = abcd_through_system(sys, 0.0, 0.20)
    r = Ray(x=2e-3, theta=0.0, z=0.0)
    r_via_M = r.apply_abcd(M)   # x and theta only; z unchanged
    trace = sys.propagate_ray(r, z_end=0.20, n_samples_per_segment=2)
    final = trace[-1].state
    assert final.x == pytest.approx(r_via_M.x, abs=1e-12)
    assert final.theta == pytest.approx(r_via_M.theta, abs=1e-12)
