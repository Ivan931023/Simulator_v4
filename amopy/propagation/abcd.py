"""Stack ABCD matrices along the optical path."""

from __future__ import annotations

from typing import List

import numpy as np

from ..core.ray import free_space_matrix


def compose_abcd(matrices: List[np.ndarray]) -> np.ndarray:
    out = np.eye(2)
    for M in matrices:
        out = M @ out
    return out


def abcd_through_system(system, z_start: float, z_end: float) -> np.ndarray:
    matrices = []
    z_cur = z_start
    for elem in system.elements:
        if elem.z < z_start or elem.z > z_end:
            continue
        d = elem.z - z_cur
        if d > 0:
            matrices.append(free_space_matrix(d))
        if hasattr(elem, "_M"):
            matrices.append(elem._M())
        z_cur = elem.z
    if z_end > z_cur:
        matrices.append(free_space_matrix(z_end - z_cur))
    return compose_abcd(matrices)


__all__ = ["compose_abcd", "abcd_through_system"]
