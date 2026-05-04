"""Free-space propagation kernels."""

from __future__ import annotations

import numpy as np


def angular_spectrum_propagate(U, dx, wavelength, dz, n=1.0):
    """Angular-spectrum propagation by ``dz``."""
    Ny, Nx = U.shape
    k = 2 * np.pi * n / wavelength
    kx = 2 * np.pi * np.fft.fftfreq(Nx, d=dx)
    ky = 2 * np.pi * np.fft.fftfreq(Ny, d=dx)
    KX, KY = np.meshgrid(kx, ky, indexing="xy")
    kz2 = k ** 2 - KX ** 2 - KY ** 2
    kernel = np.where(kz2 > 0,
                      np.exp(1j * np.sqrt(np.maximum(kz2, 0)) * dz),
                      0.0)
    return np.fft.ifft2(np.fft.fft2(U) * kernel)


def fresnel_propagate(U, dx, wavelength, dz, n=1.0):
    """Fresnel propagation by ``dz`` (single FFT, paraxial)."""
    Ny, Nx = U.shape
    k = 2 * np.pi * n / wavelength
    kx = 2 * np.pi * np.fft.fftfreq(Nx, d=dx)
    ky = 2 * np.pi * np.fft.fftfreq(Ny, d=dx)
    KX, KY = np.meshgrid(kx, ky, indexing="xy")
    kernel = np.exp(1j * k * dz) * np.exp(-1j * (KX ** 2 + KY ** 2)
                                          * dz / (2 * k))
    return np.fft.ifft2(np.fft.fft2(U) * kernel)


__all__ = ["angular_spectrum_propagate", "fresnel_propagate"]
