"""Example 5: Doppler-broadened absorption through a Rb-87 vapour cell."""

import matplotlib.pyplot as plt
import numpy as np

from amopy.components import AtomicVaporCell


def main():
    cell = AtomicVaporCell(length=0.05,
                           transition_freq=384.230484e12,
                           natural_linewidth=6.07e6,
                           temperature=300.0,
                           atomic_mass=87.0,
                           density=5e15)
    print(f"Doppler 1/e half-width: {cell.doppler_width/1e6:.1f} MHz")
    print(f"Natural linewidth:      {cell.natural_linewidth/1e6:.2f} MHz")

    f = np.linspace(-2e9, 2e9, 4001)
    T = cell.transmission(f, wavelength=780e-9)

    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(f / 1e6, T, lw=1.2, color="steelblue")
    ax.set_xlabel("detuning [MHz]")
    ax.set_ylabel("transmission")
    ax.set_title(f"Doppler-broadened absorption "
                 f"(Δν_D={cell.doppler_width/1e6:.0f} MHz @ 300 K)")
    ax.grid(alpha=0.3)
    plt.tight_layout()
    out = "examples/05_atomic_absorption.png"
    plt.savefig(out, dpi=140)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
