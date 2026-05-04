"""Optical components."""

from .base import OpticalElement
from .basic import Mirror, FlatMirror, CurvedMirror, ThinLens, BeamSplitter, Aperture, CCD
from .polarization import HalfWavePlate, QuarterWavePlate, LinearPolarizer, PolarizingBeamSplitter
from .active import AOM, EOM, PhaseSLM
from .amo import FabryPerotCavity, AtomicVaporCell, OpticalFiber, OpticalIsolator

Lens = ThinLens
HWP = HalfWavePlate
QWP = QuarterWavePlate
PBS = PolarizingBeamSplitter
SLM = PhaseSLM

__all__ = [
    "OpticalElement",
    "Mirror", "FlatMirror", "CurvedMirror", "ThinLens", "Lens",
    "BeamSplitter", "Aperture", "CCD",
    "HalfWavePlate", "HWP", "QuarterWavePlate", "QWP",
    "LinearPolarizer", "PolarizingBeamSplitter", "PBS",
    "AOM", "EOM", "PhaseSLM", "SLM",
    "FabryPerotCavity", "AtomicVaporCell", "OpticalFiber", "OpticalIsolator",
]
