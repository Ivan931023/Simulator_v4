"""Smoke tests + physics-correctness for components."""

import numpy as np
import pytest

from amopy import OpticalSystem, GaussianBeam, JonesVector
from amopy.components import (
    Lens, CurvedMirror, Aperture,
    PBS,
    AOM, EOM,
    FabryPerotCavity, AtomicVaporCell, OpticalFiber, OpticalIsolator,
)


def test_lens_focuses_gaussian_beam():
    sys = OpticalSystem(wavelength=780e-9)
    sys.add(Lens(z=0.10, focal_length=0.05))
    beam = GaussianBeam.from_waist(w0=2e-3, wavelength=780e-9)
    trace = sys.propagate_gaussian(beam, z_end=0.15)
    final = trace[-1].state
    expected = 780e-9 * 0.05 / (np.pi * 2e-3)
    assert final.w == pytest.approx(expected, rel=2e-3)


def test_curved_mirror_focuses():
    cm = CurvedMirror(R=0.10)
    assert cm.focal_length == pytest.approx(0.05)


def test_aperture_blocks_outside_rays():
    from amopy.core.ray import RayBundle
    bundle = RayBundle.parallel(n=21, half_height=5e-3)
    ap = Aperture(z=0.0, diameter=4e-3)
    out = ap.apply_ray(bundle)
    assert (out.intensity[np.abs(bundle.x) > 2e-3] == 0).all()
    assert (out.intensity[np.abs(bundle.x) < 2e-3] > 0).all()


def test_pbs_separates_polarisations():
    pbs = PBS(z=0.0)
    v = JonesVector(np.array([0.7, 0.7], dtype=complex))
    transmitted = pbs.apply_jones(v)
    reflected = pbs.reflected(v)
    assert transmitted.E[0] == pytest.approx(0.7)
    assert transmitted.E[1] == pytest.approx(0.0)
    assert reflected.E[0] == pytest.approx(0.0)
    assert reflected.E[1] == pytest.approx(0.7)


def test_aom_frequency_shift_and_deflection():
    aom = AOM(f_rf=80e6, order=+1, sound_velocity=4200)
    assert aom.frequency_shift == 80e6
    deflection = aom.deflection(780e-9)
    expected = 780e-9 * 80e6 / 4200
    assert deflection == pytest.approx(expected, rel=1e-9)


def test_eom_sideband_carrier_at_zero_depth():
    eom = EOM(f_mod=10e6, depth=0.0, mode="phase")
    orders, amps = eom.sideband_amplitudes(k_max=3)
    assert np.abs(amps[orders == 0]).item() == pytest.approx(1.0, abs=1e-3)
    for k in [1, -1, 2, -2, 3, -3]:
        assert np.abs(amps[orders == k]).item() == pytest.approx(0.0, abs=1e-3)


def test_eom_power_conservation():
    eom = EOM(depth=2.0, mode="phase")
    _, amps = eom.sideband_amplitudes(k_max=8)
    total = float(np.sum(np.abs(amps) ** 2))
    assert total == pytest.approx(1.0, rel=2e-3)


def test_cavity_fsr_and_finesse():
    cav = FabryPerotCavity(length=0.10, R1=0.99, R2=0.99)
    c = 299_792_458.0
    assert cav.fsr == pytest.approx(c / (2 * 0.10), rel=1e-9)
    expected_finesse = np.pi * np.sqrt(0.99) / (1 - 0.99)
    assert cav.finesse == pytest.approx(expected_finesse, rel=1e-3)


def test_cavity_on_resonance_transmission():
    R1 = R2 = 0.99
    cav = FabryPerotCavity(length=0.10, R1=R1, R2=R2)
    T_on = float(cav.transmission(0.0))
    expected = (1 - R1) * (1 - R2) / (1 - np.sqrt(R1 * R2)) ** 2
    assert T_on == pytest.approx(expected, rel=1e-3)


def test_atom_cell_doppler_width():
    cell = AtomicVaporCell(transition_freq=384.230484e12,
                           temperature=300.0, atomic_mass=87.0)
    KB = 1.380_649e-23
    AMU = 1.660_539e-27
    v = np.sqrt(2 * KB * 300.0 / (87.0 * AMU))
    expected = 384.230484e12 * v / 299_792_458.0
    assert cell.doppler_width == pytest.approx(expected, rel=1e-9)


def test_fiber_coupling_optimal():
    fiber = OpticalFiber(mode_field_radius=2.5e-6, insertion_loss_dB=0.0)
    beam = GaussianBeam.from_waist(w0=2.5e-6, wavelength=780e-9)
    eta = fiber.coupling_efficiency(beam)
    assert eta == pytest.approx(1.0, rel=1e-9)


def test_fiber_coupling_mismatched():
    fiber = OpticalFiber(mode_field_radius=2.5e-6, insertion_loss_dB=0.0)
    beam = GaussianBeam.from_waist(w0=10e-6, wavelength=780e-9)
    eta = fiber.coupling_efficiency(beam)
    assert eta < 0.5
    assert eta > 0.0


def test_isolator_45deg_output():
    iso = OpticalIsolator(insertion_loss_dB=0.0)
    v = iso.apply_jones(JonesVector.linear(0.0))
    assert v.azimuth == pytest.approx(np.pi / 4, abs=1e-9)
