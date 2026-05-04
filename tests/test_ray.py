"""Tests for the Ray / RayBundle classes and ABCD matrices."""

import numpy as np
import pytest

from amopy import Ray
from amopy.core.ray import (
    RayBundle, free_space_matrix, thin_lens_matrix,
    flat_interface_matrix, curved_interface_matrix,
)


def test_ray_free_propagation():
    r = Ray(x=0.0, theta=1e-3, z=0.0)
    r2 = r.at(0.5)
    assert r2.x == pytest.approx(0.5e-3, abs=1e-12)
    assert r2.theta == 1e-3
    assert r2.z == 0.5


def test_ray_through_lens():
    r = Ray(x=2e-3, theta=0.0)
    r = r.apply_abcd(thin_lens_matrix(0.1)).at(0.1)
    assert abs(r.x) < 1e-12


def test_telescope_marginal_ray():
    f1, f2 = 0.05, 0.20
    M = (free_space_matrix(0.0) @
         thin_lens_matrix(f2) @
         free_space_matrix(f1 + f2) @
         thin_lens_matrix(f1))
    r = Ray(x=0.0, theta=1e-3)
    out = r.apply_abcd(M)
    assert out.theta == pytest.approx(-1e-3 * f1 / f2, rel=1e-9)


def test_bundle_parallel_focuses():
    bundle = RayBundle.parallel(n=11, half_height=5e-3)
    bundle = bundle.apply_abcd(thin_lens_matrix(0.1)).at(0.1)
    assert np.allclose(bundle.x, 0.0, atol=1e-12)


def test_flat_interface_snell():
    n1, n2 = 1.0, 1.5
    M = flat_interface_matrix(n1, n2)
    r = Ray(x=0.0, theta=10e-3)
    out = r.apply_abcd(M)
    assert out.theta == pytest.approx(10e-3 * n1 / n2)


def test_curved_interface_lensmaker_limit():
    M = curved_interface_matrix(1.0, 1.0, R=0.05)
    np.testing.assert_allclose(M, np.eye(2), atol=1e-12)
