"""Example 3: Polarisation control through HWP + QWP."""

import sys as _sys

import matplotlib.pyplot as plt
import numpy as np

from amopy import OpticalSystem, JonesVector
from amopy.components import HWP, QWP, LinearPolarizer
from amopy.visualize import plot_polarization


def _safe_print(msg: str) -> None:
    try:
        print(msg)
    except UnicodeEncodeError:
        print(msg.encode("ascii", "replace").decode("ascii"))


def main():
    sys = OpticalSystem(wavelength=780e-9)
    sys.add(LinearPolarizer(z=0.00, angle=0.0), name="Pol")
    sys.add(HWP(z=0.05, angle=np.pi / 8), name="HWP@22.5deg")
    sys.add(QWP(z=0.10, angle=0.0), name="QWP@0deg")

    jv_in = JonesVector.linear(0.0)
    trace = sys.propagate_polarization(jv_in)

    fig, axes = plt.subplots(1, len(trace), figsize=(3 * len(trace), 3.3))
    if not hasattr(axes, "__iter__"):
        axes = [axes]
    titles = ["input"] + [tp.element.label for tp in trace[1:]]
    for ax, tp, title in zip(axes, trace, titles):
        chi_deg = np.rad2deg(tp.state.ellipticity)
        plot_polarization(tp.state, ax=ax,
                          title=f"{title}\nchi={chi_deg:+.1f} deg")
        S = tp.state.stokes
        _safe_print(f"{title:20s}  S={tuple(np.round(S, 3))}, "
                    f"chi={chi_deg:+.1f} deg")
    plt.tight_layout()
    out = "examples/03_polarization_qwp.png"
    plt.savefig(out, dpi=140)
    _safe_print(f"Saved {out}")


if __name__ == "__main__":
    main()
