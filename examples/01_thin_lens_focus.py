"""Example 1: Ray and Gaussian-beam focusing through a thin lens."""

import matplotlib.pyplot as plt
import numpy as np

from amopy import OpticalSystem, GaussianBeam
from amopy.core.ray import RayBundle
from amopy.components import Lens
from amopy.visualize import plot_ray_trace, plot_gaussian_envelope


def main():
    wavelength = 780e-9
    f = 0.10
    sys = OpticalSystem(wavelength=wavelength)
    sys.add(Lens(z=0.20, focal_length=f, aperture=10e-3), name="L1")

    bundle = RayBundle.parallel(n=9, half_height=4e-3,
                                wavelength=wavelength, z=0.0)
    trace_rays = sys.propagate_ray(bundle, z_end=0.40)

    beam = GaussianBeam.from_waist(w0=2e-3, wavelength=wavelength, z0=0)
    trace_gauss = sys.propagate_gaussian(beam, z_end=0.40)

    fig, axes = plt.subplots(2, 1, figsize=(9, 6.5), sharex=True)
    plot_ray_trace(sys, trace_rays, ax=axes[0],
                   title="Parallel rays focused by a thin lens (f=100 mm)")
    plot_gaussian_envelope(sys, trace_gauss, ax=axes[1],
                           title=f"Gaussian beam: w0={beam.w0*1e3:.1f} mm "
                                 f"-> focus w0' ~ {wavelength*f/(np.pi*beam.w0)*1e6:.1f} um")
    plt.tight_layout()
    out = "examples/01_thin_lens_focus.png"
    plt.savefig(out, dpi=140)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
