"""Polarisation tests."""

import numpy as np
import pytest

from amopy import JonesVector, JonesMatrix


def test_linear_polarizer_extinction():
    P_in = JonesMatrix.linear_polarizer(0.0)
    P_out = JonesMatrix.linear_polarizer(np.pi / 2)
    v_in = JonesVector.linear(0.0)
    v_out = P_out @ (P_in @ v_in)
    assert v_out.intensity == pytest.approx(0.0, abs=1e-12)


def test_malus_law():
    for theta in np.linspace(0, np.pi, 11):
        P1 = JonesMatrix.linear_polarizer(0.0)
        P2 = JonesMatrix.linear_polarizer(theta)
        v = JonesVector.linear(0.0)
        T = (P2 @ (P1 @ v)).intensity / v.intensity
        assert T == pytest.approx(np.cos(theta) ** 2, abs=1e-9)


def test_hwp_rotates_linear():
    for alpha in np.linspace(0, np.pi, 7):
        H = JonesMatrix.half_wave_plate(alpha)
        v = JonesVector.linear(0.0)
        v_out = H @ v
        expected = ((2 * alpha) + np.pi / 2) % np.pi - np.pi / 2
        actual = (v_out.azimuth + np.pi / 2) % np.pi - np.pi / 2
        assert actual == pytest.approx(expected, abs=1e-9)


def test_qwp_makes_circular():
    Q = JonesMatrix.quarter_wave_plate(0.0)
    v_in = JonesVector.linear(np.pi / 4)
    v_out = Q @ v_in
    chi = v_out.ellipticity
    assert abs(chi) == pytest.approx(np.pi / 4, abs=1e-9)


def test_stokes_normalisation():
    for v in [JonesVector.linear(0.5),
              JonesVector.circular_left(),
              JonesVector.circular_right(),
              JonesVector.elliptical(1.0, 0.4, 0.3, +1)]:
        S = v.stokes
        assert S[0] ** 2 == pytest.approx(S[1] ** 2 + S[2] ** 2 + S[3] ** 2,
                                          rel=1e-9)
