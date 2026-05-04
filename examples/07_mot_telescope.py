"""Example 7: A MOT-style cooling-beam telescope."""

import matplotlib.pyplot as plt
import numpy as np

from amopy import OpticalSystem, GaussianBeam
from amopy.components import Lens, FlatMirror, OpticalFiber, OpticalIsolator
from amopy.visualize import plot_gaussian_envelope


def main():
    wavelength = 780e-9
    w0_fiber = 2.5e-6
    f1 = 11e-3
    f2 = 200e-3

    w_mid = wavelength * f1 / (np.pi * w0_fiber)
    w_focus = wavelength * f2 / (np.pi * w_mid)

    sys = OpticalSystem(wavelength=wavelength)
    sys.add(OpticalFiber(z=0.0, mode_field_radius=w0_fiber,
                         insertion_loss_dB=0.5), name="Fiber")
    sys.add(Lens(z=f1, focal_length=f1, aperture=8e-3),
            name=f"L1 f={f1*1e3:.0f}mm")
    sys.add(Lens(z=2 * f1 + f2, focal_length=f2, aperture=25.4e-3),
            name=f"L2 f={f2*1e3:.0f}mm")
    sys.add(OpticalIsolator(z=2 * f1 + 2 * f2 + 0.05), name="Isolator")
    sys.add(FlatMirror(z=2 * f1 + 2 * f2 + 0.10,
                       angle_of_incidence=np.deg2rad(45)),
            name="Mirror")

    beam = GaussianBeam.from_waist(w0=w0_fiber, wavelength=wavelength,
                                   z0=0.0, power=0.020)

    z_end = 2 * f1 + 2 * f2 + 0.15
    trace = sys.propagate_gaussian(beam, z_end=z_end,
                                   n_samples_per_segment=120)

    def w_at(z_target):
        idx = int(np.argmin([abs(tp.z - z_target) for tp in trace]))
        return trace[idx].state.w

    print(f"  After L1, waist size at z={2*f1*1e3:.0f}mm: "
          f"{w_at(2*f1)*1e3:.3f} mm  (theory {w_mid*1e3:.3f} mm)")
    print(f"  Final focus at z={(2*f1+2*f2)*1e3:.0f}mm: "
          f"{w_at(2*f1+2*f2)*1e6:.1f} um  (theory {w_focus*1e6:.1f} um)")
    print(f"  Final power = {trace[-1].state.power*1e3:.2f} mW (start 20 mW)")

    fig, ax = plt.subplots(figsize=(11, 4.5))
    plot_gaussian_envelope(sys, trace, ax=ax,
                           title="MOT cooling-beam relay "
                                 "(fiber → afocal telescope → mirror)")
    plt.tight_layout()
    out = "examples/07_mot_telescope.png"
    plt.savefig(out, dpi=140)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
