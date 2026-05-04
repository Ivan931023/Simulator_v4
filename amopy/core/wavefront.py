"""Scalar wave optics: 2-D complex field on a regular grid.

Provides:

* :class:`Wavefront` storing a 2-D complex field ``U(x, y)`` with grid spacing
  ``dx``, wavelength ``lambda``.
* Free-space propagation by the angular-spectrum method (FFT-based).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple, Optional, TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from .gaussian_beam import GaussianBeam


@dataclass
class Wavefront:
    """A 2-D complex scalar field on a regular Cartesian grid."""

    U: np.ndarray
    dx: float
    wavelength: float = 780e-9
    z: float = 0.0
    n: float = 1.0

    def __post_init__(self) -> None:
        self.U = np.asarray(self.U, dtype=complex)
        if self.U.ndim != 2:
            raise ValueError("U must be a 2-D array")

    @classmethod
    def empty(cls, N: int, dx: float, wavelength: float = 780e-9, z: float = 0.0, n: float = 1.0) -> "Wavefront":
        return cls(np.zeros((N, N), dtype=complex), dx, wavelength, z, n)

    @classmethod
    def from_gaussian_beam(cls, beam: "GaussianBeam", N: int = 256, extent: Optional[float] = None) -> "Wavefront":
        from .gaussian_beam import GaussianBeam
        if not isinstance(beam, GaussianBeam):
            raise TypeError("beam must be a GaussianBeam")
        w = beam.w
        if extent is None:
            extent = 4 * w
        x = np.linspace(-extent, extent, N)
        dx = x[1] - x[0]
        X, Y = np.meshgrid(x, x, indexing="xy")
        r2 = X ** 2 + Y ** 2
        k = 2 * np.pi * beam.n / beam.wavelength
        env = np.exp(-r2 / w ** 2)
        if np.isfinite(beam.R):
            phase = np.exp(-1j * k * r2 / (2.0 * beam.R))
        else:
            phase = 1.0
        amp = np.sqrt(2.0 * beam.power / (np.pi * w ** 2))
        return cls(amp * env * phase, dx=dx, wavelength=beam.wavelength,
                   z=beam.z, n=beam.n)

    @property
    def shape(self) -> Tuple[int, int]:
        return self.U.shape  # type: ignore[return-value]

    @property
    def x(self) -> np.ndarray:
        Nx = self.U.shape[1]
        return (np.arange(Nx) - Nx // 2) * self.dx

    @property
    def y(self) -> np.ndarray:
        Ny = self.U.shape[0]
        return (np.arange(Ny) - Ny // 2) * self.dx

    @property
    def intensity(self) -> np.ndarray:
        return np.abs(self.U) ** 2

    @property
    def power(self) -> float:
        return float(self.intensity.sum() * self.dx ** 2)

    def second_moment_radius(self) -> Tuple[float, float]:
        I = self.intensity
        total = I.sum()
        if total == 0:
            return 0.0, 0.0
        x, y = self.x, self.y
        X, Y = np.meshgrid(x, y, indexing="xy")
        x_mean = (X * I).sum() / total
        y_mean = (Y * I).sum() / total
        x2 = ((X - x_mean) ** 2 * I).sum() / total
        y2 = ((Y - y_mean) ** 2 * I).sum() / total
        return float(2 * np.sqrt(x2)), float(2 * np.sqrt(y2))

    def propagate(self, dz: float) -> "Wavefront":
        if dz == 0:
            return Wavefront(self.U.copy(), self.dx,
                             self.wavelength, self.z, self.n)
        Ny, Nx = self.U.shape
        k = 2 * np.pi * self.n / self.wavelength
        kx = 2 * np.pi * np.fft.fftfreq(Nx, d=self.dx)
        ky = 2 * np.pi * np.fft.fftfreq(Ny, d=self.dx)
        KX, KY = np.meshgrid(kx, ky, indexing="xy")
        kz2 = k ** 2 - KX ** 2 - KY ** 2
        prop = np.where(kz2 > 0,
                        np.exp(1j * np.sqrt(np.maximum(kz2, 0.0)) * dz),
                        0.0)
        Uf = np.fft.fft2(self.U)
        return Wavefront(np.fft.ifft2(Uf * prop), self.dx, self.wavelength,
                         self.z + dz, self.n)

    def at(self, z: float) -> "Wavefront":
        return self.propagate(z - self.z)

    def apply_phase(self, phase: np.ndarray) -> "Wavefront":
        return Wavefront(self.U * np.exp(1j * phase), self.dx,
                         self.wavelength, self.z, self.n)

    def apply_transmission(self, t: np.ndarray) -> "Wavefront":
        return Wavefront(self.U * t, self.dx, self.wavelength, self.z, self.n)

    def __repr__(self) -> str:  # pragma: no cover
        return (f"Wavefront(shape={self.U.shape}, dx={self.dx*1e6:.2f} um, "
                f"z={self.z*1e3:.2f} mm)")


__all__ = ["Wavefront"]
