"""Active (driven) optical elements: AOM, EOM."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .base import OpticalElement
from ..core.gaussian_beam import GaussianBeam
from ..core.jones import JonesVector
from ..core.wavefront import Wavefront


@dataclass
class AOM(OpticalElement):
    """Acousto-optic modulator (Bragg cell)."""

    f_rf: float = 80e6
    order: int = 1
    efficiency: float = 0.85
    sound_velocity: float = 4200

    @property
    def frequency_shift(self) -> float:
        return self.order * self.f_rf

    def deflection(self, wavelength: float) -> float:
        return self.order * wavelength * self.f_rf / self.sound_velocity

    def apply_ray(self, ray):
        from ..core.ray import RayBundle, Ray
        theta = self.deflection(ray.wavelength)
        if isinstance(ray, RayBundle):
            return RayBundle(ray.x.copy(), ray.theta + theta,
                             z=ray.z, wavelength=ray.wavelength,
                             intensity=ray.intensity * self.efficiency)
        return Ray(x=ray.x, theta=ray.theta + theta,
                   z=ray.z, wavelength=ray.wavelength,
                   intensity=ray.intensity * self.efficiency)

    def apply_gaussian(self, beam):
        return GaussianBeam(beam.q, z=beam.z,
                            wavelength=beam.wavelength,
                            n=beam.n, power=beam.power * self.efficiency)

    def apply_wavefront(self, wf):
        k = 2 * np.pi * wf.n / wf.wavelength
        kx = k * np.sin(self.deflection(wf.wavelength))
        X, _ = np.meshgrid(wf.x, wf.y, indexing="xy")
        out = wf.apply_phase(kx * X)
        return Wavefront(out.U * np.sqrt(self.efficiency),
                         out.dx, out.wavelength, out.z, out.n)

    def apply_jones(self, jv):
        return JonesVector(jv.E * np.sqrt(self.efficiency))


@dataclass
class EOM(OpticalElement):
    """Electro-optic phase modulator."""

    f_mod: float = 10e6
    depth: float = 0.5
    mode: str = "phase"
    time: float = 0.0

    def sideband_amplitudes(self, k_max: int = 3):
        from .._compat import bessel_j
        orders = np.arange(-k_max, k_max + 1)
        if self.mode == "phase":
            amps = np.array([bessel_j(int(k), self.depth) for k in orders]) \
                * (1j) ** orders
        else:
            amps = np.zeros(orders.shape, dtype=complex)
            amps[orders == 0] = np.cos(self.depth)
            amps[abs(orders) == 1] = -1j * np.sin(self.depth) / np.sqrt(2)
        return orders, amps

    def _phase_now(self) -> float:
        if self.mode == "phase":
            return self.depth * np.sin(2 * np.pi * self.f_mod * self.time)
        return 0.0

    def _amp_now(self) -> float:
        if self.mode == "amplitude":
            return np.cos(self.depth * np.sin(2 * np.pi * self.f_mod * self.time))
        return 1.0

    def apply_gaussian(self, beam):
        return GaussianBeam(beam.q,
                            z=beam.z, wavelength=beam.wavelength,
                            n=beam.n, power=beam.power * self._amp_now() ** 2)

    def apply_wavefront(self, wf):
        out = wf.apply_phase(np.full(wf.U.shape, self._phase_now()))
        return Wavefront(out.U * self._amp_now(),
                         out.dx, out.wavelength, out.z, out.n)

    def apply_jones(self, jv):
        return JonesVector(jv.E * np.exp(1j * self._phase_now())
                           * self._amp_now())

    def apply_ray(self, ray):
        return ray


@dataclass
class PhaseSLM(OpticalElement):
    """Phase-only spatial light modulator (LCoS reflective).

    Models a HOLOEYE-class reflective phase-only SLM (e.g. PLUTO 2.1):

    * 2-D pixelated phase mask :math:`\\varphi(x,y) \\in [0, 2\\pi)`
    * built-in patterns: ``flat``, ``grating`` (blazed), ``lens`` (Fresnel),
      ``vortex``, or a user-supplied ``custom`` 2-D phase array.
    * the SLM is paraxially treated as a transmissive element here (so it
      composes with the rest of the 2-D meridional ray pipeline); the
      reflective geometry of a real device is represented by the host's
      mirror folding upstream.

    Default specs match a HOLOEYE PLUTO 2.1 panel.
    """

    pattern: str = "flat"
    grating_period: float = 50e-6        # m, blazed-grating period along x
    focal_length: float = 1.0            # m, Fresnel-lens focal length
    vortex_charge: int = 1
    pixel_pitch: float = 8e-6            # m
    resolution: tuple = (1920, 1080)
    fill_factor: float = 0.93
    diffraction_efficiency: float = 0.85  # 1st-order, blazed
    phase_levels: int = 256              # 8-bit
    custom_phase: object = None          # optional 2-D ndarray on the SLM grid

    @property
    def active_size(self):
        """Active area (width, height) in metres."""
        nx, ny = self.resolution
        p = self.pixel_pitch
        return (nx * p, ny * p)

    def deflection(self, wavelength: float) -> float:
        """First-order diffraction angle for a blazed grating, rad.

        :math:`\\theta = \\arcsin(\\lambda / \\Lambda)`; in the small-angle
        regime this collapses to :math:`\\lambda / \\Lambda`.
        """
        if self.pattern != "grating" or self.grating_period <= 0:
            return 0.0
        ratio = wavelength / self.grating_period
        return float(np.arcsin(min(1.0, ratio))) if abs(ratio) <= 1 else 0.0

    def _eta(self) -> float:
        """Combined throughput on intensity (efficiency × fill factor²)."""
        if self.pattern == "flat":
            return self.fill_factor ** 2
        return self.diffraction_efficiency * self.fill_factor ** 2

    def apply_ray(self, ray):
        from ..core.ray import Ray, RayBundle, thin_lens_matrix
        amp = float(np.sqrt(self._eta()))
        if self.pattern == "lens":
            out = ray.apply_abcd(thin_lens_matrix(self.focal_length))
        elif self.pattern == "grating":
            theta = self.deflection(ray.wavelength)
            if isinstance(ray, RayBundle):
                out = RayBundle(ray.x.copy(), ray.theta + theta,
                                z=ray.z, wavelength=ray.wavelength,
                                intensity=ray.intensity.copy())
            else:
                out = Ray(x=ray.x, theta=ray.theta + theta,
                          z=ray.z, wavelength=ray.wavelength,
                          intensity=ray.intensity)
        else:                       # flat / vortex / custom — no paraxial bend
            out = ray
        if isinstance(out, RayBundle):
            return RayBundle(out.x.copy(), out.theta.copy(),
                             z=out.z, wavelength=out.wavelength,
                             intensity=out.intensity * amp ** 2)
        return Ray(x=out.x, theta=out.theta, z=out.z,
                   wavelength=out.wavelength,
                   intensity=out.intensity * amp ** 2)

    def apply_gaussian(self, beam):
        from ..core.ray import thin_lens_matrix
        eta = self._eta()
        if self.pattern == "lens":
            out = beam.apply_abcd(thin_lens_matrix(self.focal_length))
            return GaussianBeam(out.q, z=out.z, wavelength=out.wavelength,
                                n=out.n, power=out.power * eta)
        return GaussianBeam(beam.q, z=beam.z, wavelength=beam.wavelength,
                            n=beam.n, power=beam.power * eta)

    def apply_wavefront(self, wf):
        """Multiply the field by ``exp(i·φ(x,y))`` with φ wrapped to [0, 2π)
        and quantised to ``phase_levels`` bins (true LCoS behaviour).
        Aperture limits the field to the SLM active area; outside is blocked.
        """
        X, Y = np.meshgrid(wf.x, wf.y, indexing="xy")
        k = 2 * np.pi * wf.n / wf.wavelength
        if self.custom_phase is not None:
            phi = np.asarray(self.custom_phase, dtype=float)
            if phi.shape != X.shape:
                # nearest-neighbour resample to the wavefront grid
                from numpy import linspace
                fy = (np.linspace(0, 1, X.shape[0]) * (phi.shape[0] - 1)).astype(int)
                fx = (np.linspace(0, 1, X.shape[1]) * (phi.shape[1] - 1)).astype(int)
                phi = phi[np.ix_(fy, fx)]
        elif self.pattern == "grating":
            phi = 2 * np.pi * X / self.grating_period
        elif self.pattern == "lens":
            phi = -k * (X ** 2 + Y ** 2) / (2.0 * self.focal_length)
        elif self.pattern == "vortex":
            phi = self.vortex_charge * np.arctan2(Y, X)
        else:                                # flat
            phi = np.zeros_like(X)
        # Wrap to [0, 2π) and quantise to phase_levels bins (LCoS DAC).
        phi_wrapped = np.mod(phi, 2 * np.pi)
        if self.phase_levels and self.phase_levels > 1:
            step = 2 * np.pi / self.phase_levels
            phi_wrapped = np.round(phi_wrapped / step) * step
        out = wf.apply_phase(phi_wrapped)
        # Aperture: hard rectangular stop at active area
        w, h = self.active_size
        mask = ((np.abs(X) <= w / 2) & (np.abs(Y) <= h / 2)).astype(float)
        amp = np.sqrt(self._eta())
        return Wavefront(out.U * mask * amp, out.dx,
                         out.wavelength, out.z, out.n)

    def apply_jones(self, jv):
        amp = float(np.sqrt(self._eta()))
        return JonesVector(jv.E * amp)


__all__ = ["AOM", "EOM", "PhaseSLM"]
