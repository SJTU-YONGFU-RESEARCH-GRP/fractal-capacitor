"""Dual interleaved 1-to-3-layer rectangular spiral MOM capacitor generator.

A non-comb architecture where '+' and '-' arms form 180-degree symmetric
interleaved rectangular spirals at each layer's native minimum pitch (M1 at
0.065/0.065 um, M2-M3 at 0.070/0.070 um on FreePDK45), alternating polarity
across layers and strapping via dense-tab vertical rails.
"""

from __future__ import annotations

from momcap.geometry.base import CapacitorLayout, Port, Terminal
from momcap.stackup import StackupConfig


def generate_dual_spiral_mom(
    stackup: StackupConfig,
    size_um: float = 10.0,
    add_vias: bool = True,
    name: str | None = None,
) -> CapacitorLayout:
    """Generate a 1-to-3-layer 180-degree symmetric dual interleaved spiral MOM capacitor."""
    if size_um < 2.0:
        raise ValueError("size_um must be >= 2.0")
    n_layers = stackup.num_layers
    w_top = max(l.min_width_um for l in stackup.layers)
    s_top = max(l.min_spacing_um for l in stackup.layers)

    pad_w = w_top
    min_via_pitch = 2.0 * w_top
    if add_vias and n_layers > 1 and stackup.vias:
        for via in stackup.vias:
            pad_w = max(pad_w, via.size_um + 2.0 * via.min_enclosure_um)
            min_via_pitch = max(min_via_pitch, via.size_um + via.min_spacing_um)

    # Reserve side rail width on multi-layer designs so total width ~ size_um
    side_overhead = 2.0 * (w_top + s_top) if n_layers > 1 else 0.0
    L = max(1.5, size_um - side_overhead)

    tab_ys: list[float] = []
    if n_layers > 1:
        tab_pitch = max(pad_w + s_top + 1e-3, min_via_pitch + 1e-3)
        y_start = 0.5 * pad_w
        y_end = L - 0.5 * pad_w
        n_tabs = max(2, int((y_end - y_start) // tab_pitch) + 1)
        step = (y_end - y_start) / max(1, n_tabs - 1)
        tab_ys = [y_start + i * step for i in range(n_tabs)]

    layout = CapacitorLayout(
        name=name or f"dual_spiral_{n_layers}L_S{int(round(size_um))}",
        num_layers=n_layers,
        metadata={"topology": "dual_spiral", "size_um": size_um},
    )

    for l_idx in range(n_layers):
        layer = stackup.layers[l_idx]
        w = layer.min_width_um
        s = layer.min_spacing_um
        p = w + s
        invert = (l_idx % 2 == 1)
        t_a: Terminal = "-" if invert else "+"
        t_b: Terminal = "+" if invert else "-"

        k = 0
        while True:
            d = 2.0 * k * p
            if L - 2.0 * d < 4.5 * p:
                break
            x_bot_start = 0.0 if k == 0 else d - p
            a_rects = [
                (x_bot_start, d, L - d, d + w),
                (L - d - w, d, L - d, L - d - p),
                (d + p, L - d - p - w, L - d, L - d - p),
                (d + p, d + 2.0 * p, d + p + w, L - d - p),
            ]
            for x0, y0, x1, y1 in a_rects:
                if x1 > x0 + 1e-6 and y1 > y0 + 1e-6:
                    layout.add_rect(l_idx, x0, y0, x1, y1, t_a)
                    layout.add_rect(l_idx, L - x1, L - y1, L - x0, L - y0, t_b)
            k += 1

        if n_layers > 1:
            # Minimum-width outer rails + outward via tabs
            layout.add_rect(l_idx, -(w + s_top), 0.0, -s_top, L, "+")
            layout.add_rect(l_idx, L + s_top, 0.0, L + s_top + w, L, "-")
            if pad_w > w:
                half_p = 0.5 * pad_w
                for cy in tab_ys:
                    layout.add_rect(l_idx, -(pad_w + s_top), cy - half_p, -s_top, cy + half_p, "+")
                    layout.add_rect(l_idx, L + s_top, cy - half_p, L + s_top + pad_w, cy + half_p, "-")
            # Bridge '+' and '-' spiral starts to left '+' and right '-' rails
            if not invert:
                layout.add_rect(l_idx, -s_top, 0.0, w, w, "+")
                layout.add_rect(l_idx, L - w, L - w, L + s_top, L, "-")
            else:
                layout.add_rect(l_idx, -s_top, L - w, w, L, "+")
                layout.add_rect(l_idx, L - w, 0.0, L + s_top, w, "-")

    if add_vias and n_layers > 1:
        for lower_idx in range(n_layers - 1):
            v_rule = stackup.via_between(lower_idx)
            if v_rule is None:
                continue
            for cy in tab_ys:
                layout.add_via(lower_idx, -(s_top + 0.5 * pad_w), cy, v_rule.size_um, "+")
                layout.add_via(lower_idx, L + s_top + 0.5 * pad_w, cy, v_rule.size_um, "-")

    if n_layers > 1:
        layout.ports = [
            Port(name="P_plus", terminal="+", layer_idx=0, x=-(s_top + 0.5 * pad_w), y=0.5 * L),
            Port(name="P_minus", terminal="-", layer_idx=0, x=L + s_top + 0.5 * pad_w, y=0.5 * L),
        ]
    else:
        layout.ports = [
            Port(name="P_plus", terminal="+", layer_idx=0, x=0.5 * L, y=0.5 * w_top),
            Port(name="P_minus", terminal="-", layer_idx=0, x=0.5 * L, y=L - 0.5 * w_top),
        ]
    return layout
