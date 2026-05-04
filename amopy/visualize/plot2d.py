"""2-D plotting helpers."""

from __future__ import annotations

import numpy as np


def _draw_elements(ax, system, half_height: float):
    for elem in system.elements:
        elem.draw_2d(ax, half_height=half_height)


def plot_ray_trace(system, traces, ax=None, color=None,
                   half_height=None, title="Ray trace"):
    import matplotlib.pyplot as plt
    if ax is None:
        fig, ax = plt.subplots(figsize=(9, 4))
    else:
        fig = ax.figure

    if not isinstance(traces[0], list):
        traces = [traces]

    from ..core.ray import Ray, RayBundle
    max_x = 0.0
    for tr in traces:
        for tp in tr:
            st = tp.state
            if isinstance(st, RayBundle):
                max_x = max(max_x, float(np.max(np.abs(st.x))))
            elif isinstance(st, Ray):
                max_x = max(max_x, abs(st.x))
    if half_height is None:
        half_height = max(max_x * 1.4, 5e-3)

    _draw_elements(ax, system, half_height)

    for tr in traces:
        zs = np.array([tp.z for tp in tr])
        first_state = tr[0].state
        if isinstance(first_state, RayBundle):
            n = len(first_state.x)
            xs = np.array([tp.state.x for tp in tr])
            for i in range(n):
                ax.plot(zs * 1e3, xs[:, i] * 1e3,
                        color=color or "C0", lw=0.7, alpha=0.7)
        else:
            xs = np.array([tp.state.x for tp in tr])
            ax.plot(zs * 1e3, xs * 1e3, color=color or "C0", lw=1.3)

    ax.axhline(0, color="gray", lw=0.5, alpha=0.4)
    ax.set_xlabel("z [mm]")
    ax.set_ylabel("x [mm]")
    ax.set_title(title)
    ax.set_ylim(-half_height * 1.4 * 1e3, half_height * 1.4 * 1e3)
    return fig, ax


def plot_gaussian_envelope(system, trace, ax=None,
                           color="C3", title="Gaussian beam envelope",
                           show_rays=True):
    import matplotlib.pyplot as plt
    if ax is None:
        fig, ax = plt.subplots(figsize=(9, 4))
    else:
        fig = ax.figure

    zs = np.array([tp.z for tp in trace])
    ws = np.array([tp.state.w for tp in trace])
    half_height = max(ws.max() * 1.5, 1e-3)

    _draw_elements(ax, system, half_height)
    ax.fill_between(zs * 1e3, ws * 1e3, -ws * 1e3,
                    color=color, alpha=0.25, label="±w(z)")
    ax.plot(zs * 1e3, ws * 1e3, color=color, lw=1.2)
    ax.plot(zs * 1e3, -ws * 1e3, color=color, lw=1.2)

    ax.axhline(0, color="gray", lw=0.4, alpha=0.4)
    ax.set_xlabel("z [mm]")
    ax.set_ylabel("transverse [mm]")
    ax.set_title(title)
    ax.set_ylim(-half_height * 1.4 * 1e3, half_height * 1.4 * 1e3)
    ax.legend(loc="upper right", fontsize=8)
    return fig, ax


def plot_intensity(wavefront, ax=None, title="", log=False, cmap="inferno"):
    import matplotlib.pyplot as plt
    if ax is None:
        fig, ax = plt.subplots(figsize=(5, 5))
    else:
        fig = ax.figure

    I = wavefront.intensity
    extent = np.array([wavefront.x[0], wavefront.x[-1],
                       wavefront.y[0], wavefront.y[-1]]) * 1e3
    img = np.log10(I + 1e-30) if log else I
    im = ax.imshow(img, extent=extent, origin="lower",
                   cmap=cmap, aspect="equal")
    ax.set_xlabel("x [mm]")
    ax.set_ylabel("y [mm]")
    if not title:
        title = f"|U|^2  z = {wavefront.z*1e3:.1f} mm"
    ax.set_title(title)
    fig.colorbar(im, ax=ax, fraction=0.046, label=("log10 I" if log else "I"))
    return fig, ax


def plot_polarization(jv, ax=None, title="", color="C0", label=""):
    import matplotlib.pyplot as plt
    if ax is None:
        fig, ax = plt.subplots(figsize=(4, 4))
    else:
        fig = ax.figure

    t = np.linspace(0, 2 * np.pi, 200)
    Ex = np.real(jv.E[0] * np.exp(-1j * t))
    Ey = np.real(jv.E[1] * np.exp(-1j * t))
    ax.plot(Ex, Ey, color=color, lw=1.5, label=label or None)
    dt = 0.05
    ax.annotate("",
                xy=(np.real(jv.E[0] * np.exp(-1j * dt)),
                    np.real(jv.E[1] * np.exp(-1j * dt))),
                xytext=(np.real(jv.E[0]), np.real(jv.E[1])),
                arrowprops=dict(arrowstyle="->", color=color, lw=1.3))
    a = max(np.abs(Ex).max(), np.abs(Ey).max(), 1e-9) * 1.3
    ax.set_xlim(-a, a); ax.set_ylim(-a, a); ax.set_aspect("equal")
    ax.grid(alpha=0.3)
    ax.axhline(0, color="gray", lw=0.4)
    ax.axvline(0, color="gray", lw=0.4)
    ax.set_xlabel("Ex"); ax.set_ylabel("Ey")
    if title: ax.set_title(title)
    if label: ax.legend(loc="lower right", fontsize=8)
    return fig, ax


__all__ = [
    "plot_ray_trace", "plot_gaussian_envelope",
    "plot_intensity", "plot_polarization",
]
