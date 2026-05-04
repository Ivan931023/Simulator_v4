"""AMO-specific elements: Fabry-Perot cavity, atomic vapour cell, fibre, isolator."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .base import OpticalElement
from ..core.gaussian_beam import GaussianBeam
from ..core.jones import JonesVector, JonesMatrix
from ..core.wavefront import Wavefront

C_LIGHT = 299_792_458.0
KB = 1.380_649e-23
AMU = 1.660_539e-27


@dataclass
class FabryPerotCavity(OpticalElement):
    """Linear (two-mirror) Fabry-Perot cavity."""

    length: float = 0.10
    R1: float = 0.99
    R2: float = 0.99
    n: float = 1.0
    detuning: float = 0.0

    @property
    def fsr(self) -> float:
        return C_LIGHT / (2 * self.n * self.length)

    @property
    def finesse(self) -> float:
        r = np.sqrt(self.R1 * self.R2)
        if r >= 1.0:
            return np.inf
        return np.pi * np.sqrt(r) / (1.0 - r)

    @property
    def linewidth(self) -> float:
        return self.fsr / self.finesse

    def transmission(self, freq_offset) -> np.ndarray:
        f = np.asarray(freq_offset, dtype=float)
        delta = 2 * np.pi * f / self.fsr
        r = np.sqrt(self.R1 * self.R2)
        F = (4 * r) / (1 - r) ** 2
        T1, T2 = 1 - self.R1, 1 - self.R2
        return T1 * T2 / ((1 - r) ** 2 * (1 + F * np.sin(delta / 2) ** 2))

    def reflection(self, freq_offset) -> np.ndarray:
        f = np.asarray(freq_offset, dtype=float)
        delta = 2 * np.pi * f / self.fsr
        r1 = np.sqrt(self.R1)
        r2 = np.sqrt(self.R2)
        num = r1 - r2 * np.exp(1j * delta)
        den = 1 - r1 * r2 * np.exp(1j * delta)
        return np.abs(num / den) ** 2

    def _T_now(self) -> float:
        return float(self.transmission(self.detuning))

    def apply_gaussian(self, beam):
        return GaussianBeam(beam.q, z=beam.z,
                            wavelength=beam.wavelength,
                            n=beam.n, power=beam.power * self._T_now())

    def apply_wavefront(self, wf):
        return Wavefront(wf.U * np.sqrt(self._T_now()),
                         wf.dx, wf.wavelength, wf.z, wf.n)

    def apply_jones(self, jv):
        return JonesVector(jv.E * np.sqrt(self._T_now()))

    def apply_ray(self, ray):
        return ray

    def draw_2d(self, ax, half_height=5e-3):  # pragma: no cover
        h = half_height * 0.7
        ax.plot([self.z - self.length / 2] * 2, [-h, h], "k", lw=2)
        ax.plot([self.z + self.length / 2] * 2, [-h, h], "k", lw=2)
        if self.label:
            ax.annotate(self.label, (self.z, h * 1.4),
                        ha="center", fontsize=8)


@dataclass
class AtomicVaporCell(OpticalElement):
    """Doppler-broadened two-level atomic medium."""

    length: float = 0.05
    transition_freq: float = 384.230484e12
    natural_linewidth: float = 6.07e6
    temperature: float = 300.0
    atomic_mass: float = 87.0
    density: float = 1e16
    sigma0: float = None
    detuning: float = 0.0

    @property
    def doppler_width(self) -> float:
        m = self.atomic_mass * AMU
        v_p = np.sqrt(2 * KB * self.temperature / m)
        return self.transition_freq * v_p / C_LIGHT

    def _sigma0(self, wavelength: float) -> float:
        if self.sigma0 is not None:
            return self.sigma0
        return 3 * wavelength ** 2 / (2 * np.pi)

    def absorption_profile(self, freq_offset, wavelength=780e-9):
        from .._compat import voigt_profile
        # `doppler_width` is the 1/e half-width of the Maxwellian on intensity:
        # I(f) ~ exp(-(f/Δν_D)^2). The Gaussian σ is therefore Δν_D / sqrt(2).
        sigma = self.doppler_width / np.sqrt(2.0)
        gamma = self.natural_linewidth / 2.0
        f = np.asarray(freq_offset, dtype=float)
        V = voigt_profile(f, sigma, gamma)
        sigma_peak = self._sigma0(wavelength)
        peak = voigt_profile(np.array(0.0), sigma, gamma)
        peak_val = float(np.asarray(peak).item()) if np.asarray(peak).ndim == 0 \
            else float(np.asarray(peak).max())
        return self.density * sigma_peak * V / max(peak_val, 1e-300)

    def transmission(self, freq_offset, wavelength=780e-9):
        alpha = self.absorption_profile(freq_offset, wavelength)
        return np.exp(-alpha * self.length)

    def _T_now(self, wavelength: float) -> float:
        return float(self.transmission(self.detuning, wavelength))

    def apply_gaussian(self, beam):
        T = self._T_now(beam.wavelength)
        return GaussianBeam(beam.q, z=beam.z,
                            wavelength=beam.wavelength,
                            n=beam.n, power=beam.power * T)

    def apply_wavefront(self, wf):
        T = self._T_now(wf.wavelength)
        return Wavefront(wf.U * np.sqrt(T),
                         wf.dx, wf.wavelength, wf.z, wf.n)

    def apply_jones(self, jv):
        T = self._T_now(780e-9)
        return JonesVector(jv.E * np.sqrt(T))

    def apply_ray(self, ray):
        return ray

    def draw_2d(self, ax, half_height=5e-3):  # pragma: no cover
        from matplotlib.patches import Rectangle
        h = half_height * 0.6
        ax.add_patch(Rectangle((self.z - self.length / 2, -h),
                               self.length, 2 * h,
                               facecolor="lightsteelblue", alpha=0.5,
                               edgecolor="steelblue"))
        if self.label:
            ax.annotate(self.label, (self.z, h * 1.35),
                        ha="center", fontsize=8, color="steelblue")


@dataclass
class OpticalFiber(OpticalElement):
    """Idealised single-mode fibre."""

    mode_field_radius: float = 2.5e-6
    insertion_loss_dB: float = 1.0
    polarization_maintaining: bool = True
    length: float = 1.0

    @property
    def insertion_loss(self) -> float:
        return 10 ** (-self.insertion_loss_dB / 10.0)

    def coupling_efficiency(self, beam: GaussianBeam) -> float:
        w1 = beam.w
        w2 = self.mode_field_radius
        eta = (2 * w1 * w2 / (w1 ** 2 + w2 ** 2)) ** 2
        return float(eta * self.insertion_loss)

    def apply_gaussian(self, beam):
        eta = self.coupling_efficiency(beam)
        return GaussianBeam.from_waist(
            w0=self.mode_field_radius, wavelength=beam.wavelength,
            z0=beam.z, z=beam.z, n=beam.n,
            power=beam.power * eta)

    def apply_jones(self, jv):
        if self.polarization_maintaining:
            return JonesVector(jv.E * np.sqrt(self.insertion_loss))
        from ..core.jones import JonesMatrix
        return JonesMatrix.rotator(np.deg2rad(30)) @ \
            JonesVector(jv.E * np.sqrt(self.insertion_loss))

    def apply_wavefront(self, wf):
        from ..core.gaussian_beam import GaussianBeam as _G
        ref_beam = _G.from_waist(self.mode_field_radius, wf.wavelength,
                                 z0=wf.z, z=wf.z, n=wf.n)
        ref = Wavefront.from_gaussian_beam(ref_beam, N=wf.U.shape[0],
                                           extent=wf.x.max())
        ip = (np.conj(ref.U) * wf.U).sum() * wf.dx ** 2
        norm = (np.abs(ref.U) ** 2).sum() * wf.dx ** 2
        amp = ip / norm
        out = ref.U * amp * np.sqrt(self.insertion_loss)
        return Wavefront(out, wf.dx, wf.wavelength, wf.z, wf.n)

    def apply_ray(self, ray):
        return ray

    def draw_2d(self, ax, half_height=5e-3):  # pragma: no cover
        from matplotlib.patches import Rectangle
        h = half_height * 0.3
        ax.add_patch(Rectangle((self.z - 1.5e-3, -h), 3e-3, 2 * h,
                               facecolor="orange", alpha=0.6, edgecolor="darkorange"))
        if self.label:
            ax.annotate(self.label, (self.z, h * 3),
                        ha="center", fontsize=8, color="darkorange")


@dataclass
class OpticalIsolator(OpticalElement):
    """Faraday optical isolator (forward direction)."""

    insertion_loss_dB: float = 0.5
    isolation_dB: float = 30.0

    def apply_jones(self, jv):
        jv_in = JonesMatrix.linear_polarizer(0.0) @ jv
        jv_out = JonesMatrix.rotator(np.pi / 4) @ jv_in
        amp = (10 ** (-self.insertion_loss_dB / 10)) ** 0.5
        return JonesVector(jv_out.E * amp)

    def apply_gaussian(self, beam):
        loss = 10 ** (-self.insertion_loss_dB / 10)
        return GaussianBeam(beam.q, z=beam.z,
                            wavelength=beam.wavelength,
                            n=beam.n, power=beam.power * loss)

    def apply_wavefront(self, wf):
        loss = 10 ** (-self.insertion_loss_dB / 10)
        return Wavefront(wf.U * np.sqrt(loss),
                         wf.dx, wf.wavelength, wf.z, wf.n)

    def apply_ray(self, ray):
        return ray

    def draw_2d(self, ax, half_height=5e-3):  # pragma: no cover
        from matplotlib.patches import Rectangle
        h = half_height * 0.55
        ax.add_patch(Rectangle((self.z - 3e-3, -h), 6e-3, 2 * h,
                               facecolor="indianred", alpha=0.5, edgecolor="darkred"))
        if self.label:
            ax.annotate(self.label, (self.z, h * 1.4),
                        ha="center", fontsize=8, color="darkred")


__all__ = [
    "FabryPerotCavity", "AtomicVaporCell",
    "OpticalFiber", "OpticalIsolator",
]
