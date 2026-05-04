"""Gaussian beam in the q-parameter formalism.

A paraxial Gaussian beam is fully described (per transverse direction) by::

    1 / q(z) = 1 / R(z) - i * lambda / (pi * n * w(z)^2)

When the beam passes a paraxial element with ABCD matrix M::

    q' = (A q + B) / (C q + D)
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class GaussianBeam:
    """A Gaussian beam at axial position ``z``, propagating in ``+z``."""

    q: complex
    z: float = 0.0
    wavelength: float = 780e-9
    n: float = 1.0
    power: float = 1.0

    @classmethod
    def from_waist(cls, w0, wavelength, z0=0.0, z=None, n=1.0, power=1.0):
        zR = np.pi * n * w0 ** 2 / wavelength
        if z is None:
            z = z0
        q = (z - z0) + 1j * zR
        return cls(q=complex(q), z=z, wavelength=wavelength, n=n, power=power)

    @classmethod
    def from_w_R(cls, w, R, wavelength, z=0.0, n=1.0, power=1.0):
        if np.isinf(R):
            inv_q = 0 - 1j * wavelength / (np.pi * n * w ** 2)
        else:
            inv_q = 1.0 / R - 1j * wavelength / (np.pi * n * w ** 2)
        return cls(q=1.0 / inv_q, z=z, wavelength=wavelength, n=n, power=power)

    @property
    def w(self) -> float:
        inv = (1.0 / self.q).imag
        if inv >= 0:
            raise ValueError("Imaginary part of 1/q must be negative")
        return float(np.sqrt(-self.wavelength / (np.pi * self.n * inv)))

    @property
    def R(self) -> float:
        re = (1.0 / self.q).real
        return np.inf if re == 0 else float(1.0 / re)

    @property
    def w0(self) -> float:
        zR = self.q.imag
        return float(np.sqrt(self.wavelength * zR / (np.pi * self.n)))

    @property
    def z_R(self) -> float:
        return float(self.q.imag)

    @property
    def z_waist(self) -> float:
        return float(self.z - self.q.real)

    @property
    def divergence(self) -> float:
        return float(self.wavelength / (np.pi * self.n * self.w0))

    @property
    def gouy_phase(self) -> float:
        return float(np.arctan(self.q.real / self.q.imag))

    def at(self, z: float) -> "GaussianBeam":
        d = z - self.z
        return GaussianBeam(q=self.q + d, z=z,
                            wavelength=self.wavelength,
                            n=self.n, power=self.power)

    def apply_abcd(self, M: np.ndarray, n_out=None) -> "GaussianBeam":
        A, B = float(M[0, 0]), float(M[0, 1])
        C, D = float(M[1, 0]), float(M[1, 1])
        q_new = (A * self.q + B) / (C * self.q + D)
        return GaussianBeam(q=complex(q_new), z=self.z,
                            wavelength=self.wavelength,
                            n=n_out if n_out is not None else self.n,
                            power=self.power)

    def __repr__(self) -> str:  # pragma: no cover
        return (f"GaussianBeam(z={self.z*1e3:.2f} mm, w={self.w*1e6:.1f} um, "
                f"R={self.R*1e3:.2f} mm, w0={self.w0*1e6:.1f} um, "
                f"zR={self.z_R*1e3:.2f} mm)")


__all__ = ["GaussianBeam"]
