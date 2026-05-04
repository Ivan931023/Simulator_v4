"""Polarisation optics: HWP, QWP, polariser, PBS."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .base import OpticalElement
from ..core.jones import JonesMatrix, JonesVector


@dataclass
class _LinearRetarder(OpticalElement):
    angle: float = 0.0
    phase: float = 0.0

    def _jones(self) -> JonesMatrix:
        return JonesMatrix.retarder(self.phase, self.angle)

    def apply_jones(self, jv: JonesVector) -> JonesVector:
        return self._jones() @ jv

    def draw_2d(self, ax, half_height=5e-3):  # pragma: no cover
        from matplotlib.patches import Rectangle
        h = half_height * 0.6
        col = "goldenrod"
        ax.add_patch(Rectangle((self.z - 1e-3, -h), 2e-3, 2 * h,
                               facecolor=col, alpha=0.4, edgecolor=col))
        if self.label:
            ax.annotate(self.label, (self.z, h * 1.4),
                        ha="center", fontsize=8, color=col)


@dataclass
class HalfWavePlate(_LinearRetarder):
    def __post_init__(self):
        self.phase = np.pi


@dataclass
class QuarterWavePlate(_LinearRetarder):
    def __post_init__(self):
        self.phase = np.pi / 2


@dataclass
class LinearPolarizer(OpticalElement):
    angle: float = 0.0

    def apply_jones(self, jv: JonesVector) -> JonesVector:
        return JonesMatrix.linear_polarizer(self.angle) @ jv

    def draw_2d(self, ax, half_height=5e-3):  # pragma: no cover
        from matplotlib.patches import Rectangle
        h = half_height * 0.6
        ax.add_patch(Rectangle((self.z - 1e-3, -h), 2e-3, 2 * h,
                               facecolor="lightgray", edgecolor="k"))
        if self.label:
            ax.annotate(self.label, (self.z, h * 1.4),
                        ha="center", fontsize=8)


@dataclass
class PolarizingBeamSplitter(OpticalElement):
    def apply_jones(self, jv: JonesVector) -> JonesVector:
        return JonesVector(np.array([jv.E[0], 0.0], dtype=complex))

    def reflected(self, jv: JonesVector) -> JonesVector:
        return JonesVector(np.array([0.0, jv.E[1]], dtype=complex))

    def draw_2d(self, ax, half_height=5e-3):  # pragma: no cover
        from matplotlib.patches import Rectangle
        h = half_height * 0.7
        ax.add_patch(Rectangle((self.z - h, -h), 2 * h, 2 * h,
                               fill=False, edgecolor="purple", lw=1.2))
        ax.plot([self.z - h, self.z + h], [-h, h], color="purple", lw=1.5)
        if self.label:
            ax.annotate(self.label, (self.z, h * 1.5),
                        ha="center", fontsize=8, color="purple")


__all__ = [
    "HalfWavePlate", "QuarterWavePlate",
    "LinearPolarizer", "PolarizingBeamSplitter",
]
