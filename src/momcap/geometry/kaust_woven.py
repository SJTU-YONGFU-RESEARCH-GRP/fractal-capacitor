"""KAUST-inspired 3D over-under interwoven differential MOM capacitor generator.

Implements the multi-layer woven lattice topology from Elshurafa et al. (KAUST,
IEEE/ASME JMEMS 2012): even layers (M1, M3) carry horizontal weft tracks and
odd layers (M2) carry vertical warp tracks, with alternating '+'/'-' polarity
and staggered checkerboard via stacks at same-polarity intersections (i % 2 == j % 2).
Opposite-polarity intersections cross over/under across the ILD without shorting,
while all same-polarity tracks are tied into a 2D mesh for ultra-low R_s and high Q.
"""

from __future__ import annotations

from momcap.geometry.base import CapacitorLayout, Port, Terminal
from momcap.stackup import StackupConfig


def generate_kaust_woven_mom(
    stackup: StackupConfig,
    size_um: float = 10.0,
    add_vias: bool = True,
    name: str | None = None,
) -> CapacitorLayout:
    """Generate a 1-to-3-layer KAUST-style 3D over-under interwoven MOM capacitor."""
    if size_um < 2.0:
        raise ValueError("size_um must be >= 2.0")
    n_layers = stackup.num_layers
    w_top = max(l.min_width_um for l in stackup.layers)
    s_top = max(l.min_spacing_um for l in stackup.layers)

    pad_w = w_top
    if add_vias and n_layers > 1 and stackup.vias:
        pad_w = max(w_top, *(v.size_um + 2.0 * v.min_enclosure_um for v in stackup.vias))

    # Staggered checkerboard via pads only face adjacent w_min tracks, not other pads.
    pitch = 0.5 * pad_w + 0.5 * w_top + s_top + 1e-3 if n_layers > 1 else (w_top + s_top)
    n = max(4, int((size_um - pad_w) // pitch) + 1)
    if n % 2 == 1:
        n -= 1
    span = (n - 1) * pitch + pad_w

    layout = CapacitorLayout(
        name=name or f"kaust_woven_{n_layers}L_S{int(round(size_um))}",
        num_layers=n_layers,
        metadata={"topology": "kaust_woven", "size_um": size_um, "grid_n": n},
    )

    if n_layers == 1:
        # Single-layer planar fallback: alternating tracks strapped by left/right rails.
        for j in range(n):
            pol: Terminal = "+" if j % 2 == 0 else "-"
            cy = 0.5 * w_top + j * pitch
            if pol == "+":
                layout.add_rect(0, w_top, cy - 0.5 * w_top, span - w_top - s_top, cy + 0.5 * w_top, "+")
            else:
                layout.add_rect(0, w_top + s_top, cy - 0.5 * w_top, span - w_top, cy + 0.5 * w_top, "-")
        y_top = (n - 1) * pitch + w_top
        layout.add_rect(0, 0.0, 0.0, w_top, y_top, "+")
        layout.add_rect(0, span - w_top, 0.0, span, y_top, "-")
        layout.ports = [
            Port(name="P_plus", terminal="+", layer_idx=0, x=0.5 * w_top, y=0.5 * y_top),
            Port(name="P_minus", terminal="-", layer_idx=0, x=span - 0.5 * w_top, y=0.5 * y_top),
        ]
        return layout

    half_p = 0.5 * pad_w
    for l_idx in range(n_layers):
        w = stackup.layers[l_idx].min_width_um
        half_w = 0.5 * w
        is_vert = (l_idx % 2 == 1)
        if not is_vert:
            for j in range(n):
                pol = "+" if j % 2 == 0 else "-"
                cy = half_p + j * pitch
                pad_is = [i for i in range(n) if (i % 2) == (j % 2)]
                cursor = 0.0
                for i in pad_is:
                    cx = half_p + i * pitch
                    if cx - half_p > cursor + 1e-6:
                        layout.add_rect(l_idx, cursor, cy - half_w, cx - half_p, cy + half_w, pol)
                    layout.add_rect(l_idx, cx - half_p, cy - half_p, cx + half_p, cy + half_p, pol)
                    cursor = cx + half_p
                if span > cursor + 1e-6:
                    layout.add_rect(l_idx, cursor, cy - half_w, span, cy + half_w, pol)
        else:
            for i in range(n):
                pol = "+" if i % 2 == 0 else "-"
                cx = half_p + i * pitch
                pad_js = [j for j in range(n) if (i % 2) == (j % 2)]
                cursor = 0.0
                for j in pad_js:
                    cy = half_p + j * pitch
                    if cy - half_p > cursor + 1e-6:
                        layout.add_rect(l_idx, cx - half_w, cursor, cx + half_w, cy - half_p, pol)
                    layout.add_rect(l_idx, cx - half_p, cy - half_p, cx + half_p, cy + half_p, pol)
                    cursor = cy + half_p
                if span > cursor + 1e-6:
                    layout.add_rect(l_idx, cx - half_w, cursor, cx + half_w, span, pol)

    if add_vias:
        for lower_idx in range(n_layers - 1):
            v_rule = stackup.via_between(lower_idx)
            if v_rule is None:
                continue
            for i in range(n):
                for j in range(n):
                    if (i % 2) == (j % 2):
                        pol = "+" if i % 2 == 0 else "-"
                        layout.add_via(
                            lower_idx,
                            half_p + i * pitch,
                            half_p + j * pitch,
                            v_rule.size_um,
                            pol,
                        )

    layout.ports = [
        Port(name="P_plus", terminal="+", layer_idx=0, x=half_p, y=half_p),
        Port(name="P_minus", terminal="-", layer_idx=0, x=half_p + pitch, y=half_p + pitch),
    ]
    return layout
