"""Tests for the Gaussian-beam q-parameter."""

import numpy as np
import pytest

from amopy import GaussianBeam
from amopy.core.ray import thin_lens_matrix, free_space_matrix


def test_waist_constructor():
    g = GaussianBeam.from_waist(w0=1e-3, wavelength=780e-9)
    assert g.w == pytest.approx(1e-3)
    assert np.isinf(g.R)
    expected_zR = np.pi * (1e-3) ** 2 / 780e-9
    assert g.z_R == pytest.approx(expected_zR, rel=1e-9)


def test_free_propagation_grows():
    g = GaussianBeam.from_waist(w0=1e-3, wavelength=780e-9)
    g2 = g.at(g.z_R)
    assert g2.w == pytest.approx(np.sqrt(2) * 1e-3, rel=1e-9)


def test_lens_focal_spot():
    wavelength = 780e-9
    w0 = 2e-3
    f = 0.05
    g = GaussianBeam.from_waist(w0=w0, wavelength=wavelength)
    g = g.apply_abcd(thin_lens_matrix(f)).at(f)
    expected = wavelength * f / (np.pi * w0)
    assert g.w == pytest.approx(expected, rel=2e-3)


def test_q_parameter_consistency():
    g = GaussianBeam.from_waist(w0=0.5e-3, wavelength=780e-9, z=1e-3)
    w, R = g.w, g.R
    g2 = GaussianBeam.from_w_R(w=w, R=R, wavelength=780e-9, z=g.z)
    assert g2.q == pytest.approx(g.q, rel=1e-9)


def test_far_field_divergence():
    g = GaussianBeam.from_waist(w0=1e-3, wavelength=780e-9)
    expected = 780e-9 / (np.pi * 1e-3)
    assert g.divergence == pytest.approx(expected, rel=1e-9)


def test_abcd_law_consistency():
    g = GaussianBeam.from_waist(w0=1e-3, wavelength=780e-9)
    M = free_space_matrix(0.5)
    g_abcd = g.apply_abcd(M)
    g_at = g.at(g.z + 0.5)
    assert g_abcd.q == pytest.approx(g_at.q + 0, rel=1e-9)
