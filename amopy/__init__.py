"""amopy — optical-path simulator for AMO physics experiments.

Three layers, share the same component objects:

* :mod:`amopy.core.ray` — geometric (paraxial) ray tracing
* :mod:`amopy.core.gaussian_beam` — Gaussian beam q-parameter (ABCD)
* :mod:`amopy.core.wavefront` — 2-D scalar wave optics (Fresnel/angular spectrum)

Polarisation is handled separately via :mod:`amopy.core.jones`.
"""

from .core.ray import Ray, RayBundle
from .core.gaussian_beam import GaussianBeam
from .core.jones import JonesVector, JonesMatrix
from .core.wavefront import Wavefront
from .system import OpticalSystem

__all__ = [
    "Ray",
    "RayBundle",
    "GaussianBeam",
    "JonesVector",
    "JonesMatrix",
    "Wavefront",
    "OpticalSystem",
]

__version__ = "0.1.0"
