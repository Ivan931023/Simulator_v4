"""Example 6: AOM double-pass — frequency shift and EOM sidebands."""

import matplotlib.pyplot as plt
import numpy as np

from amopy import OpticalSystem, GaussianBeam
from amopy.components import AOM, EOM


def main():
    sys = OpticalSystem(wavelength=780e-9)
    sys.add(AOM(z=0.05, f_rf=80e6, order=+1, efficiency=0.85), name="AOM1")
    sys.add(AOM(z=0.15, f_rf=80e6, order=+1, efficiency=0.85), name="AOM2")
    sys.add(EOM(z=0.25, f_mod=10e6, depth=1.0, mode="phase"), name="EOM")

    beam = GaussianBeam.from_waist(w0=0.5e-3, wavelength=780e-9, z0=0)
    trace = sys.propagate_gaussian(beam, z_end=0.30)

    total_shift = 0.0
    total_deflection = 0.0
    for elem in sys.elements:
        if isinstance(elem, AOM):
            total_shift += elem.frequency_shift
            total_deflection += elem.deflection(beam.wavelength)
    print(f"Final beam power:      {trace[-1].state.power*1e3:.2f} mW (start 1 W)")
    print(f"Total optical-frequency shift: {total_shift/1e6:.1f} MHz")
    print(f"Total deflection angle:        {total_deflection*1e3:.2f} mrad")

    eom = sys["EOM"]
    orders, amps = eom.sideband_amplitudes(k_max=4)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    axes[0].stem(orders, np.abs(amps) ** 2)
    axes[0].set_xlabel("sideband order k")
    axes[0].set_ylabel("|J_k(m)|^2 power fraction")
    axes[0].set_title(f"EOM phase-modulation spectrum, m={eom.depth}")
    axes[0].grid(alpha=0.3)

    zs = np.array([tp.z for tp in trace])
    Ps = np.array([tp.state.power for tp in trace])
    axes[1].plot(zs * 1e3, Ps, lw=1.5, color="C2")
    axes[1].set_xlabel("z [mm]")
    axes[1].set_ylabel("optical power [W]")
    axes[1].set_title("Power throughput (each AOM η=0.85)")
    axes[1].grid(alpha=0.3)
    for elem in sys.elements:
        axes[1].axvline(elem.z * 1e3, color="gray", alpha=0.3, lw=0.8)

    plt.tight_layout()
    out = "examples/06_aom_double_pass.png"
    plt.savefig(out, dpi=140)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
