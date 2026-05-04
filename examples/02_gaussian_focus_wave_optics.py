"""Example 2: Wave-optics view of a focusing Gaussian beam.

Compares the Gaussian-beam (ABCD) prediction for the spot size at the focus
to the diffractive (FFT-based angular-spectrum) result.
"""

import matplotlib.pyplot as plt
import numpy as np

from amopy import OpticalSystem, GaussianBeam, Wavefront
from amopy.components import Lens
from amopy.visualize import plot_intensity


def main():
    wavelength = 780e-9
    f = 0.05
    w0 = 0.3e-3   # small enough that focus >> grid dx

    sys = OpticalSystem(wavelength=wavelength)
    sys.add(Lens(z=0.10, focal_length=f), name="L1")

    beam = GaussianBeam.from_waist(w0=w0, wavelength=wavelength, z0=0)
    wf = Wavefront.from_gaussian_beam(beam, N=1024, extent=3e-3)
    trace_wf = sys.propagate_wavefront(
        wf, z_end=0.10 + f,
        record_at=[0.10 + f * 0.5, 0.10 + f * 0.9, 0.10 + f, 0.10 + f * 1.1]
    )
    records = [tp for tp in trace_wf if tp.note == "record"]
    focus_wf = records[2]
    wx, wy = focus_wf.state.second_moment_radius()

    w_theory = wavelength * f / (np.pi * w0)
    print(f"Wavefront focal spot 1/e^2 radius: wx={wx*1e6:.2f} um, "
          f"wy={wy*1e6:.2f} um")
    print(f"ABCD theory:                        {w_theory*1e6:.2f} um")

    fig, axes = plt.subplots(1, 4, figsize=(16, 4))
    for ax, rec in zip(axes, records[:4]):
        plot_intensity(rec.state, ax=ax,
                       title=f"z = {rec.z*1e3:.1f} mm")
    plt.tight_layout()
    out = "examples/02_gaussian_focus_wave_optics.png"
    plt.savefig(out, dpi=140)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
