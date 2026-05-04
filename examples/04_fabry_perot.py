"""Example 4: Fabry-Perot cavity transmission spectrum."""

import matplotlib.pyplot as plt
import numpy as np

from amopy.components import FabryPerotCavity


def main():
    cav = FabryPerotCavity(length=0.10, R1=0.99, R2=0.99)
    print(f"FSR        = {cav.fsr/1e6:.2f} MHz")
    print(f"Finesse    = {cav.finesse:.1f}")
    print(f"Linewidth  = {cav.linewidth/1e3:.2f} kHz")

    f = np.linspace(-1.5 * cav.fsr, 1.5 * cav.fsr, 4001)
    T = cav.transmission(f)
    R = cav.reflection(f)

    fig, ax = plt.subplots(2, 1, figsize=(9, 5), sharex=True)
    ax[0].plot(f / 1e6, T, lw=1.0, color="tab:blue")
    ax[0].set_ylabel("T")
    ax[0].set_title(f"Fabry-Perot transmission, FSR={cav.fsr/1e6:.1f} MHz, "
                    f"Finesse={cav.finesse:.0f}")
    ax[0].grid(alpha=0.3)
    ax[1].plot(f / 1e6, R, lw=1.0, color="tab:red")
    ax[1].set_ylabel("R")
    ax[1].set_xlabel("frequency offset [MHz]")
    ax[1].grid(alpha=0.3)
    plt.tight_layout()
    out = "examples/04_fabry_perot.png"
    plt.savefig(out, dpi=140)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
