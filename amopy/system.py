"""High-level container for an optical setup."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, List, Optional, Tuple, Union, Any

import numpy as np

from .components.base import OpticalElement
from .core.gaussian_beam import GaussianBeam
from .core.jones import JonesVector
from .core.ray import Ray, RayBundle
from .core.wavefront import Wavefront


@dataclass
class TracePoint:
    """One snapshot of the simulation at axial position ``z``."""
    z: float
    state: Any
    element: Optional[OpticalElement] = None
    note: str = ""


@dataclass
class OpticalSystem:
    """An ordered collection of optical elements, sorted by ``z``."""

    wavelength: float = 780e-9
    elements: List[OpticalElement] = field(default_factory=list)
    z_start: float = 0.0
    z_end: float = 1.0

    def add(self, element: OpticalElement, name: str = "") -> OpticalElement:
        if name:
            element.label = name
        self.elements.append(element)
        self.elements.sort(key=lambda e: e.z)
        if element.z > self.z_end:
            self.z_end = element.z + 0.05
        return element

    def __getitem__(self, key: Union[int, str]) -> OpticalElement:
        if isinstance(key, str):
            for e in self.elements:
                if getattr(e, "label", None) == key:
                    return e
            raise KeyError(key)
        return self.elements[key]

    def __len__(self) -> int:
        return len(self.elements)

    def __iter__(self) -> Iterable[OpticalElement]:
        return iter(self.elements)

    def _upcoming(self, z_cur: float):
        """Elements at z >= z_cur (inclusive), in order, paired with their z."""
        return [(e.z, e) for e in self.elements if e.z >= z_cur]

    def propagate_ray(self, ray: Union[Ray, RayBundle], z_end: Optional[float] = None, n_samples_per_segment: int = 8) -> List[TracePoint]:
        if z_end is None:
            z_end = self.z_end
        trace: List[TracePoint] = []
        cur = ray
        trace.append(TracePoint(z=cur.z, state=cur, note="start"))
        upcoming = self._upcoming(cur.z)
        events = upcoming + [(z_end, None)]
        for z_target, elem in events:
            if z_target < cur.z:
                continue
            if n_samples_per_segment > 1:
                samples = np.linspace(cur.z, z_target, n_samples_per_segment)
                for zs_i in samples[1:-1]:
                    trace.append(TracePoint(z=float(zs_i),
                                            state=cur.at(float(zs_i)),
                                            note="free"))
            cur = cur.at(z_target)
            if elem is None:
                trace.append(TracePoint(z=z_target, state=cur, note="end"))
            else:
                cur = elem.apply_ray(cur)
                trace.append(TracePoint(z=z_target, state=cur,
                                        element=elem, note="element"))
        return trace

    def propagate_gaussian(self, beam: GaussianBeam, z_end: Optional[float] = None, n_samples_per_segment: int = 64) -> List[TracePoint]:
        if z_end is None:
            z_end = self.z_end
        trace: List[TracePoint] = []
        cur = beam
        trace.append(TracePoint(z=cur.z, state=cur, note="start"))
        upcoming = self._upcoming(cur.z)
        events = upcoming + [(z_end, None)]
        for z_target, elem in events:
            if z_target < cur.z:
                continue
            if n_samples_per_segment > 1:
                samples = np.linspace(cur.z, z_target, n_samples_per_segment)
                for zs_i in samples[1:-1]:
                    trace.append(TracePoint(z=float(zs_i),
                                            state=cur.at(float(zs_i)),
                                            note="free"))
            cur = cur.at(z_target)
            if elem is None:
                trace.append(TracePoint(z=z_target, state=cur, note="end"))
            else:
                cur = elem.apply_gaussian(cur)
                trace.append(TracePoint(z=z_target, state=cur,
                                        element=elem, note="element"))
        return trace

    def propagate_wavefront(self, wf: Wavefront, z_end: Optional[float] = None, record_at: Optional[Iterable[float]] = None) -> List[TracePoint]:
        if z_end is None:
            z_end = self.z_end
        record_at_list = list(record_at) if record_at is not None else []
        trace: List[TracePoint] = []
        cur = wf
        trace.append(TracePoint(z=cur.z, state=cur, note="start"))
        events: List[Tuple[float, Optional[OpticalElement], str]] = []
        for e in self.elements:
            events.append((e.z, e, "element"))
        for z in record_at_list:
            events.append((z, None, "record"))
        events.append((z_end, None, "end"))
        events.sort(key=lambda x: x[0])
        for z_e, elem, tag in events:
            if z_e < cur.z:
                continue
            cur = cur.at(z_e)
            if elem is not None:
                cur = elem.apply_wavefront(cur)
            trace.append(TracePoint(z=z_e, state=cur, element=elem, note=tag))
        return trace

    def propagate_polarization(self, jv: JonesVector) -> List[TracePoint]:
        trace: List[TracePoint] = [TracePoint(z=self.z_start, state=jv,
                                              note="start")]
        cur = jv
        for elem in self.elements:
            cur = elem.apply_jones(cur)
            trace.append(TracePoint(z=elem.z, state=cur,
                                    element=elem, note="element"))
        return trace


__all__ = ["OpticalSystem", "TracePoint"]
