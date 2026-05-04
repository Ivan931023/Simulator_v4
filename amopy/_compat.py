"""Drop-in replacements for the small handful of ``scipy.special`` functions
that ``amopy`` uses, in case scipy is not installed.

If scipy is available we just re-export the canonical implementations.
"""

from __future__ import annotations

import numpy as np

# numpy 2.x renames trapz -> trapezoid; keep both working.
_trapz = getattr(np, "trapezoid", None) or np.trapz

try:                                                    # pragma: no cover
    from scipy.special import jv as _jv
    from scipy.special import voigt_profile as _voigt_profile

    bessel_j = _jv
    voigt_profile = _voigt_profile
    HAS_SCIPY = True

except ImportError:                                     # pragma: no cover
    HAS_SCIPY = False

    def bessel_j(n, x):  # type: ignore[no-redef]
        """Bessel function of the first kind J_n(x), via numerical integration::

            J_n(x) = (1/π) ∫₀^π cos(x sin θ - n θ) dθ

        Supports scalar or 1-D ``x``; ``n`` is treated as a scalar.
        """
        n_val = float(np.asarray(n).item()) if np.ndim(n) == 0 else np.asarray(n)
        x_arr = np.asarray(x, dtype=float)
        N = 1024
        theta = np.linspace(0.0, np.pi, N)
        if np.ndim(n_val) == 0 and x_arr.ndim == 0:
            integrand = np.cos(float(x_arr) * np.sin(theta) - n_val * theta)
            return _trapz(integrand, theta) / np.pi
        if np.ndim(n_val) == 0:
            integrand = np.cos(x_arr[..., None] * np.sin(theta) - n_val * theta)
            return _trapz(integrand, theta, axis=-1) / np.pi
        # n is array, x must be scalar or broadcastable
        x_b = x_arr if x_arr.ndim else float(x_arr)
        integrand = np.cos(x_b * np.sin(theta)
                           - np.asarray(n_val)[..., None] * theta)
        return _trapz(integrand, theta, axis=-1) / np.pi

    def voigt_profile(x, sigma, gamma):  # type: ignore[no-redef]
        """Voigt profile via Faddeeva-w approximation.

        For ``sigma <= 0`` this returns a pure Lorentzian; for ``gamma <= 0``
        a pure Gaussian.  Both edge cases avoid divide-by-zero.
        """
        x = np.asarray(x, dtype=float)
        if sigma is None or float(sigma) <= 0:
            g = max(float(gamma), 1e-300)
            return g / (np.pi * (x ** 2 + g ** 2))
        if float(gamma) <= 0:
            s = float(sigma)
            return np.exp(-x ** 2 / (2 * s ** 2)) / (s * np.sqrt(2 * np.pi))
        s = float(sigma)
        z = (x + 1j * float(gamma)) / (s * np.sqrt(2))
        return _wofz_approx(z).real / (s * np.sqrt(2 * np.pi))


def _wofz_approx(z: np.ndarray) -> np.ndarray:
    """Approximate w(z) = exp(-z^2) erfc(-i z) via a continued-fraction
    Hui-Armstrong series; ~1e-6 accuracy for moderate |z|."""
    z = np.asarray(z, dtype=complex)
    a = np.array([
        122.607931777104326, 214.382388694706425, 181.928533092181549,
        93.155580458138441, 30.180142196210589, 5.912626209773153,
        0.564189583562615,
    ], dtype=complex)
    b = np.array([
        122.607931773875350, 352.730625110963558, 457.334478783897737,
        348.703917719495792, 170.354001821091472, 53.992906912940207,
        10.479857114260399, 1.0,
    ], dtype=complex)
    iz = -1j * z
    num = np.polyval(a, iz)
    den = np.polyval(b, iz)
    return num / den


__all__ = ["bessel_j", "voigt_profile", "HAS_SCIPY"]
