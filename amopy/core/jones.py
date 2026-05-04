"""Jones-calculus polarisation tools."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Union

import numpy as np


@dataclass
class JonesVector:
    """Polarisation state ``E = (Ex, Ey)`` (column vector)."""

    E: np.ndarray

    def __post_init__(self) -> None:
        self.E = np.asarray(self.E, dtype=complex).reshape(2)

    @classmethod
    def linear(cls, angle=0.0, amplitude=1.0) -> "JonesVector":
        return cls(amplitude * np.array([np.cos(angle), np.sin(angle)],
                                        dtype=complex))

    @classmethod
    def circular_right(cls, amplitude=1.0) -> "JonesVector":
        return cls(amplitude / np.sqrt(2) * np.array([1, -1j], dtype=complex))

    @classmethod
    def circular_left(cls, amplitude=1.0) -> "JonesVector":
        return cls(amplitude / np.sqrt(2) * np.array([1, 1j], dtype=complex))

    @classmethod
    def elliptical(cls, a, b, angle=0.0, handedness=1) -> "JonesVector":
        Ex0 = a
        Ey0 = 1j * handedness * b
        c, s = np.cos(angle), np.sin(angle)
        return cls(np.array([c * Ex0 - s * Ey0, s * Ex0 + c * Ey0], dtype=complex))

    @property
    def intensity(self) -> float:
        return float(np.abs(self.E[0]) ** 2 + np.abs(self.E[1]) ** 2)

    @property
    def stokes(self) -> np.ndarray:
        Ex, Ey = self.E
        S0 = np.abs(Ex) ** 2 + np.abs(Ey) ** 2
        S1 = np.abs(Ex) ** 2 - np.abs(Ey) ** 2
        S2 = 2 * np.real(np.conj(Ex) * Ey)
        S3 = -2 * np.imag(np.conj(Ex) * Ey)
        return np.array([S0, S1, S2, S3], dtype=float)

    @property
    def azimuth(self) -> float:
        _, S1, S2, _ = self.stokes
        return 0.5 * np.arctan2(S2, S1)

    @property
    def ellipticity(self) -> float:
        S0, _, _, S3 = self.stokes
        return 0.5 * np.arcsin(np.clip(S3 / max(S0, 1e-30), -1.0, 1.0))

    def normalised(self) -> "JonesVector":
        n = np.sqrt(self.intensity)
        if n == 0:
            return JonesVector(self.E.copy())
        return JonesVector(self.E / n)

    def __repr__(self) -> str:  # pragma: no cover
        return f"JonesVector({self.E[0]:+.3f}, {self.E[1]:+.3f})"


@dataclass
class JonesMatrix:
    """A 2x2 complex Jones matrix."""

    M: np.ndarray

    def __post_init__(self) -> None:
        self.M = np.asarray(self.M, dtype=complex).reshape(2, 2)

    @classmethod
    def linear_polarizer(cls, angle=0.0) -> "JonesMatrix":
        c, s = np.cos(angle), np.sin(angle)
        return cls(np.array([[c * c, c * s], [c * s, s * s]], dtype=complex))

    @classmethod
    def half_wave_plate(cls, angle=0.0) -> "JonesMatrix":
        return cls.retarder(np.pi, angle)

    @classmethod
    def quarter_wave_plate(cls, angle=0.0) -> "JonesMatrix":
        return cls.retarder(np.pi / 2.0, angle)

    @classmethod
    def retarder(cls, phase, angle=0.0) -> "JonesMatrix":
        c, s = np.cos(angle), np.sin(angle)
        R = np.array([[c, s], [-s, c]], dtype=complex)
        D = np.array([[1, 0], [0, np.exp(-1j * phase)]], dtype=complex)
        Rinv = np.array([[c, -s], [s, c]], dtype=complex)
        return cls(Rinv @ D @ R)

    @classmethod
    def rotator(cls, angle) -> "JonesMatrix":
        c, s = np.cos(angle), np.sin(angle)
        return cls(np.array([[c, -s], [s, c]], dtype=complex))

    @classmethod
    def identity(cls) -> "JonesMatrix":
        return cls(np.eye(2, dtype=complex))

    def __matmul__(self, other):
        if isinstance(other, JonesVector):
            return JonesVector(self.M @ other.E)
        if isinstance(other, JonesMatrix):
            return JonesMatrix(self.M @ other.M)
        return NotImplemented

    def __mul__(self, scalar):
        return JonesMatrix(self.M * scalar)

    __rmul__ = __mul__

    def __repr__(self) -> str:  # pragma: no cover
        return f"JonesMatrix(\n{self.M}\n)"


__all__ = ["JonesVector", "JonesMatrix"]
