"""Base class for every optical element."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np

from ..core.gaussian_beam import GaussianBeam
from ..core.jones import JonesVector
from ..core.wavefront import Wavefront


@dataclass
class OpticalElement:
    """Base class.  ``z`` is the axial position [m]; ``label`` is for plots."""

    z: float = 0.0
    label: str = ""
    aperture: Optional[float] = None

    def apply_ray(self, ray):
        return ray

    def apply_gaussian(self, beam: GaussianBeam) -> GaussianBeam:
        return beam

    def apply_wavefront(self, wf: Wavefront) -> Wavefront:
        return wf

    def apply_jones(self, jv: JonesVector) -> JonesVector:
        return jv

    def draw_2d(self, ax, half_height: float = 5e-3) -> None:  # pragma: no cover
        ax.plot([self.z, self.z], [-half_height, half_height],
                color="k", lw=1.0, alpha=0.4)
        if self.label:
            ax.annotate(self.label, (self.z, half_height * 1.1),
                        ha="center", fontsize=8)

    def _check_aperture(self, x: np.ndarray):
        if self.aperture is None:
            return np.ones_like(x, dtype=bool)
        return np.abs(x) <= 0.5 * self.aperture


__all__ = ["OpticalElement"]
