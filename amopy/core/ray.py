"""Geometric (paraxial) ray tracing in the meridional plane.

We represent a ray by its transverse position ``x`` and angle ``theta`` with
respect to the optical (``z``) axis.  Propagation through a distance ``d`` and
through any thin optical element are described by ``2x2`` ABCD matrices acting
on the column vector ``(x, theta)``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

import numpy as np


@dataclass
class Ray:
    """A single paraxial ray."""

    x: float = 0.0
    theta: float = 0.0
    z: float = 0.0
    wavelength: float = 780e-9
    intensity: float = 1.0

    @property
    def vector(self) -> np.ndarray:
        return np.array([[self.x], [self.theta]], dtype=float)

    def at(self, z: float) -> "Ray":
        d = z - self.z
        return Ray(x=self.x + d * self.theta, theta=self.theta,
                   z=z, wavelength=self.wavelength,
                   intensity=self.intensity)

    def apply_abcd(self, M: np.ndarray) -> "Ray":
        v = M @ self.vector
        return Ray(x=float(v[0, 0]), theta=float(v[1, 0]),
                   z=self.z, wavelength=self.wavelength,
                   intensity=self.intensity)

    def __repr__(self) -> str:  # pragma: no cover
        return (f"Ray(x={self.x*1e3:.3f} mm, "
                f"theta={self.theta*1e3:.3f} mrad, "
                f"z={self.z*1e3:.3f} mm, "
                f"I={self.intensity:.3g})")


@dataclass
class RayBundle:
    """A collection of rays sharing axial position and wavelength."""

    x: np.ndarray
    theta: np.ndarray
    z: float = 0.0
    wavelength: float = 780e-9
    intensity: np.ndarray = field(default=None, repr=False)

    def __post_init__(self) -> None:
        self.x = np.asarray(self.x, dtype=float)
        self.theta = np.asarray(self.theta, dtype=float)
        if self.x.shape != self.theta.shape:
            raise ValueError("x and theta must have the same shape")
        if self.intensity is None:
            self.intensity = np.ones_like(self.x)
        else:
            self.intensity = np.asarray(self.intensity, dtype=float)

    @classmethod
    def fan(cls, n=11, x=0.0, half_angle=5e-3, z=0.0, wavelength=780e-9):
        thetas = np.linspace(-half_angle, half_angle, n)
        xs = np.full_like(thetas, x)
        return cls(xs, thetas, z=z, wavelength=wavelength)

    @classmethod
    def parallel(cls, n=11, half_height=5e-3, theta=0.0, z=0.0, wavelength=780e-9):
        xs = np.linspace(-half_height, half_height, n)
        thetas = np.full_like(xs, theta)
        return cls(xs, thetas, z=z, wavelength=wavelength)

    def at(self, z: float) -> "RayBundle":
        d = z - self.z
        return RayBundle(self.x + d * self.theta, self.theta.copy(),
                         z=z, wavelength=self.wavelength,
                         intensity=self.intensity.copy())

    def apply_abcd(self, M: np.ndarray) -> "RayBundle":
        new_x = M[0, 0] * self.x + M[0, 1] * self.theta
        new_theta = M[1, 0] * self.x + M[1, 1] * self.theta
        return RayBundle(new_x, new_theta, z=self.z,
                         wavelength=self.wavelength,
                         intensity=self.intensity.copy())

    def __getitem__(self, idx) -> "RayBundle":
        return RayBundle(np.atleast_1d(self.x[idx]),
                         np.atleast_1d(self.theta[idx]),
                         z=self.z, wavelength=self.wavelength,
                         intensity=np.atleast_1d(self.intensity[idx]))

    def __len__(self) -> int:
        return int(self.x.size)

    def __iter__(self) -> Iterable[Ray]:
        for i in range(len(self)):
            yield Ray(float(self.x[i]), float(self.theta[i]),
                      z=self.z, wavelength=self.wavelength)


def free_space_matrix(d: float) -> np.ndarray:
    return np.array([[1.0, d], [0.0, 1.0]])


def thin_lens_matrix(f: float) -> np.ndarray:
    return np.array([[1.0, 0.0], [-1.0 / f, 1.0]])


def flat_interface_matrix(n1: float, n2: float) -> np.ndarray:
    return np.array([[1.0, 0.0], [0.0, n1 / n2]])


def curved_interface_matrix(n1: float, n2: float, R: float) -> np.ndarray:
    return np.array([[1.0, 0.0], [(n1 - n2) / (R * n2), n1 / n2]])


def curved_mirror_matrix(R: float) -> np.ndarray:
    return thin_lens_matrix(R / 2.0)


__all__ = [
    "Ray", "RayBundle",
    "free_space_matrix", "thin_lens_matrix",
    "flat_interface_matrix", "curved_interface_matrix",
    "curved_mirror_matrix",
]
