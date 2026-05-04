"""Mirrors, lenses, beam splitters, apertures."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .base import OpticalElement
from ..core.ray import (
    Ray, RayBundle, thin_lens_matrix, curved_mirror_matrix,
)
from ..core.gaussian_beam import GaussianBeam
from ..core.wavefront import Wavefront


@dataclass
class Mirror(OpticalElement):
    angle_of_incidence: float = 0.0
    reflectivity: float = 1.0

    def apply_jones(self, jv):
        from ..core.jones import JonesVector
        return JonesVector(jv.E * np.sqrt(self.reflectivity))


@dataclass
class FlatMirror(Mirror):
    def _M(self) -> np.ndarray:
        return np.eye(2)

    def apply_ray(self, ray):
        return ray

    def apply_gaussian(self, beam):
        return beam

    def draw_2d(self, ax, half_height=5e-3):  # pragma: no cover
        a = self.angle_of_incidence
        h = half_height
        dx = h * np.sin(a)
        dz = h * np.cos(a)
        ax.plot([self.z - dx, self.z + dx], [-dz, dz],
                color="dimgray", lw=2)
        if self.label:
            ax.annotate(self.label, (self.z, h * 1.1),
                        ha="center", fontsize=8)


@dataclass
class CurvedMirror(Mirror):
    R: float = 1.0

    @property
    def focal_length(self) -> float:
        return self.R / 2.0

    def _M(self) -> np.ndarray:
        return curved_mirror_matrix(self.R)

    def apply_ray(self, ray):
        return ray.apply_abcd(self._M())

    def apply_gaussian(self, beam):
        return beam.apply_abcd(self._M())

    def apply_wavefront(self, wf):
        k = 2 * np.pi * wf.n / wf.wavelength
        X, Y = np.meshgrid(wf.x, wf.y, indexing="xy")
        phase = -k * (X ** 2 + Y ** 2) / (2 * self.focal_length)
        return wf.apply_phase(phase)

    def draw_2d(self, ax, half_height=5e-3):  # pragma: no cover
        h = half_height
        n = 25
        theta = np.linspace(-0.3, 0.3, n)
        sign = 1 if self.R > 0 else -1
        zc = self.z + sign * abs(self.R) * (1 - np.cos(theta))
        xc = abs(self.R) * np.sin(theta)
        m = np.abs(xc) < h
        ax.plot(zc[m], xc[m], color="dimgray", lw=2)
        if self.label:
            ax.annotate(self.label, (self.z, h * 1.1),
                        ha="center", fontsize=8)


@dataclass
class ThinLens(OpticalElement):
    focal_length: float = 0.1

    def _M(self) -> np.ndarray:
        return thin_lens_matrix(self.focal_length)

    def apply_ray(self, ray):
        if isinstance(ray, RayBundle) and self.aperture is not None:
            mask = self._check_aperture(ray.x)
            ray = RayBundle(ray.x, ray.theta, z=ray.z,
                            wavelength=ray.wavelength,
                            intensity=ray.intensity * mask)
        elif isinstance(ray, Ray) and self.aperture is not None:
            if abs(ray.x) > 0.5 * self.aperture:
                return Ray(x=ray.x, theta=ray.theta, z=ray.z,
                           wavelength=ray.wavelength, intensity=0.0)
        return ray.apply_abcd(self._M())

    def apply_gaussian(self, beam):
        return beam.apply_abcd(self._M())

    def apply_wavefront(self, wf):
        k = 2 * np.pi * wf.n / wf.wavelength
        X, Y = np.meshgrid(wf.x, wf.y, indexing="xy")
        phase = -k * (X ** 2 + Y ** 2) / (2 * self.focal_length)
        out = wf.apply_phase(phase)
        if self.aperture is not None:
            R2 = X ** 2 + Y ** 2
            t = (R2 <= (0.5 * self.aperture) ** 2).astype(float)
            out = out.apply_transmission(t)
        return out

    def draw_2d(self, ax, half_height=5e-3):  # pragma: no cover
        h = self.aperture / 2 if self.aperture else half_height
        c = "tab:blue" if self.focal_length > 0 else "tab:red"
        ax.annotate("", xy=(self.z, h), xytext=(self.z, -h),
                    arrowprops=dict(arrowstyle="<->", color=c, lw=1.5))
        if self.label:
            ax.annotate(self.label, (self.z, h * 1.15),
                        ha="center", fontsize=8, color=c)


@dataclass
class BeamSplitter(OpticalElement):
    transmittance: float = 0.5

    def apply_jones(self, jv):
        from ..core.jones import JonesVector
        return JonesVector(jv.E * np.sqrt(self.transmittance))

    def apply_gaussian(self, beam):
        return GaussianBeam(beam.q, z=beam.z,
                            wavelength=beam.wavelength,
                            n=beam.n,
                            power=beam.power * self.transmittance)

    def apply_ray(self, ray):
        return ray

    def apply_wavefront(self, wf):
        return Wavefront(wf.U * np.sqrt(self.transmittance),
                         wf.dx, wf.wavelength, wf.z, wf.n)

    def draw_2d(self, ax, half_height=5e-3):  # pragma: no cover
        h = half_height
        ax.plot([self.z - h * 0.7, self.z + h * 0.7],
                [-h * 0.7, h * 0.7], color="purple", lw=1.5)
        if self.label:
            ax.annotate(self.label, (self.z, h * 1.3),
                        ha="center", fontsize=8, color="purple")


@dataclass
class Aperture(OpticalElement):
    diameter: float = 5e-3

    def __post_init__(self):
        self.aperture = self.diameter

    def apply_ray(self, ray):
        if isinstance(ray, RayBundle):
            mask = self._check_aperture(ray.x)
            return RayBundle(ray.x, ray.theta, z=ray.z,
                             wavelength=ray.wavelength,
                             intensity=ray.intensity * mask)
        if abs(ray.x) > self.diameter / 2:
            return Ray(x=ray.x, theta=ray.theta, z=ray.z,
                       wavelength=ray.wavelength,
                       intensity=0.0)
        return ray

    def apply_wavefront(self, wf):
        X, Y = np.meshgrid(wf.x, wf.y, indexing="xy")
        t = (X ** 2 + Y ** 2 <= (self.diameter / 2) ** 2).astype(float)
        return wf.apply_transmission(t)

    def draw_2d(self, ax, half_height=5e-3):  # pragma: no cover
        h = self.diameter / 2
        H = max(h * 1.6, half_height)
        ax.plot([self.z, self.z], [h, H], color="k", lw=2)
        ax.plot([self.z, self.z], [-H, -h], color="k", lw=2)
        if self.label:
            ax.annotate(self.label, (self.z, H * 1.05),
                        ha="center", fontsize=8)


@dataclass
class CCD(OpticalElement):
    """A CCD camera that captures the 2-D intensity profile.

    Acts as a perfect absorber: ``apply_*`` returns a beam whose power has
    been deposited on the sensor.  Use :py:meth:`capture` after a wavefront
    propagation to read out the (binned) intensity image.
    """

    pixel_size: float = 6.5e-6        # m  (typical CCD pixel)
    sensor_width: float = 13e-3       # m
    sensor_height: float = 13e-3      # m
    well_depth: float = 1e5           # photoelectrons
    last_image: object = None         # populated on apply_wavefront
    last_intensity: float = 0.0
    hits: list = None

    def __post_init__(self):
        if self.hits is None:
            self.hits = []

    def reset(self):
        self.hits = []
        self.last_image = None
        self.last_intensity = 0.0

    def apply_ray(self, ray):
        # Record hit position(s) so a coarse profile can be reconstructed.
        from ..core.ray import RayBundle
        if isinstance(ray, RayBundle):
            for xi, ti, ii in zip(ray.x, ray.theta, ray.intensity):
                self.hits.append((float(xi), 0.0, float(ii)))
            self.last_intensity += float(ray.intensity.sum())
        else:
            self.hits.append((ray.x, 0.0, ray.intensity))
            self.last_intensity += ray.intensity
        # CCD absorbs — return a "blocked" ray
        from ..core.ray import Ray
        return Ray(x=ray.x if not isinstance(ray, RayBundle) else 0.0,
                   theta=0.0, z=ray.z, wavelength=ray.wavelength,
                   intensity=0.0)

    def apply_gaussian(self, beam):
        from ..core.gaussian_beam import GaussianBeam
        self.last_intensity += beam.power
        return GaussianBeam(beam.q, z=beam.z, wavelength=beam.wavelength,
                            n=beam.n, power=0.0)

    def apply_wavefront(self, wf):
        """Capture the intensity image (down-sampled to sensor pixels)."""
        import numpy as np
        I = np.abs(wf.U) ** 2
        # Crop to the sensor area
        x = wf.x; y = wf.y
        mask_x = np.abs(x) <= self.sensor_width / 2
        mask_y = np.abs(y) <= self.sensor_height / 2
        sub = I[np.ix_(mask_y, mask_x)]
        # Bin to pixel size
        bin_x = max(1, int(round(self.pixel_size / wf.dx)))
        bin_y = max(1, int(round(self.pixel_size / wf.dx)))
        ny, nx = sub.shape
        ny2 = (ny // bin_y) * bin_y
        nx2 = (nx // bin_x) * bin_x
        sub2 = sub[:ny2, :nx2].reshape(ny2 // bin_y, bin_y,
                                       nx2 // bin_x, bin_x).sum(axis=(1, 3))
        self.last_image = sub2
        self.last_intensity = float(sub.sum() * wf.dx ** 2)
        return wf

    def apply_jones(self, jv):
        from ..core.jones import JonesVector
        self.last_intensity += jv.intensity
        return JonesVector(np.zeros(2, dtype=complex))

    def capture(self):
        """Return ``(intensity_image, total_power)`` from the most recent
        wavefront propagation.  ``None`` if nothing has been captured yet."""
        return (self.last_image, self.last_intensity)


__all__ = [
    "Mirror", "FlatMirror", "CurvedMirror", "ThinLens",
    "BeamSplitter", "Aperture", "CCD",
]
