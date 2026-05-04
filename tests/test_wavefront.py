"""Wave-optics tests."""

import numpy as np
import pytest

from amopy import GaussianBeam, Wavefront, OpticalSystem
from amopy.components import Lens


def test_wavefront_from_gaussian_recovers_waist():
    g = GaussianBeam.from_waist(w0=0.3e-3, wavelength=780e-9)
    wf = Wavefront.from_gaussian_beam(g, N=512, extent=2e-3)
    wx, wy = wf.second_moment_radius()
    assert wx == pytest.approx(0.3e-3, rel=2e-2)
    assert wy == pytest.approx(0.3e-3, rel=2e-2)


def test_free_space_diffraction_at_zR():
    g = GaussianBeam.from_waist(w0=0.3e-3, wavelength=780e-9)
    wf = Wavefront.from_gaussian_beam(g, N=512, extent=3e-3)
    wf2 = wf.propagate(g.z_R)
    wx, wy = wf2.second_moment_radius()
    expected = np.sqrt(2) * 0.3e-3
    assert wx == pytest.approx(expected, rel=3e-2)


def test_lens_focal_spot_via_wavefront():
    wavelength = 780e-9
    w0 = 0.3e-3
    f = 0.05
    sys = OpticalSystem(wavelength=wavelength)
    sys.add(Lens(z=0.10, focal_length=f))
    g = GaussianBeam.from_waist(w0=w0, wavelength=wavelength)
    wf = Wavefront.from_gaussian_beam(g, N=1024, extent=3e-3)
    trace = sys.propagate_wavefront(wf, z_end=0.10 + f)
    wx, _ = trace[-1].state.second_moment_radius()
    expected = wavelength * f / (np.pi * w0)
    assert wx == pytest.approx(expected, rel=5e-2)
