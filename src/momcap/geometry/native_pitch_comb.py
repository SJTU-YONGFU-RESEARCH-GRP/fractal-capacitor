"""Native-pitch 1-to-3-layer 3D Vernier comb MOM capacitor generator.

Uses each metal layer's own native minimum width and spacing (e.g. M1 at
0.065/0.065 um, M2-M3 at 0.070/0.070 um on FreePDK45) instead of coarsening M1
to M2/M3 rules, creating a 3D Vernier interweave across M1-M2 with dense-tab
outer vertical rails.
"""

from __future__ import annotations

from momcap.geometry.base import CapacitorLayout, Port, Terminal
from momcap.stackup import StackupConfig


def generate_native_pitch_comb_mom(
    stackup: StackupConfig,
    core_width_um: float = 10.0,
    finger_length_um: float = 10.0,
    add_vias: bool = True,
    name: str | None = None,
) -> CapacitorLayout:
    """Generate a 1-to-3-layer native-pitch alternating comb MOM capacitor."""
    n_layers = stackup.num_layers
    w_top = max(l.min_width_um for l in stackup.layers)
    s_top = max(l.min_spacing_um for l in stackup.layers)
    pitch_top = w_top + s_top

    # Snap core_width_um to an even finger count on the coarsest layer
    nf_top = max(4, int(round((core_width_um - w_top) / pitch_top)) + 1)
    if n_layers > 1 and (nf_top % 2 == 1):
        nf_top += 1
    total_core_w = (nf_top - 1) * pitch_top + w_top

    pad_w = w_top
    min_via_pitch = 2.0 * w_top
    if add_vias and n_layers > 1 and stackup.vias:
        for via in stackup.vias:
            pad_w = max(pad_w, via.size_um + 2.0 * via.min_enclosure_um)
            min_via_pitch = max(min_via_pitch, via.size_um + via.min_spacing_um)

    tab_pitch = max(pad_w + s_top + 1e-3, min_via_pitch + 1e-3)
    gap_rail = s_top
    y_top_1 = finger_length_um + 2.0 * w_top + s_top

    tab_ys: list[float] = []
    if n_layers > 1:
        y_start = 0.5 * pad_w
        y_end = y_top_1 - 0.5 * pad_w
        n_tabs = max(2, int((y_end - y_start) // tab_pitch) + 1)
        step = (y_end - y_start) / max(1, n_tabs - 1)
        tab_ys = [y_start + i * step for i in range(n_tabs)]

    layout = CapacitorLayout(
        name=name or f"native_pitch_comb_{n_layers}L_W{int(round(core_width_um))}",
        num_layers=n_layers,
        metadata={
            "topology": "native_pitch_comb",
            "core_width_um": total_core_w,
            "finger_length_um": finger_length_um,
        },
    )

    for l_idx in range(n_layers):
        layer = stackup.layers[l_idx]
        w = layer.min_width_um
        s = layer.min_spacing_um
        pitch = w + s
        invert = (l_idx % 2 == 1)
        bot_t: Terminal = "-" if invert else "+"
        top_t: Terminal = "+" if invert else "-"

        if n_layers > 1:
            layout.add_rect(l_idx, -(w + gap_rail), 0.0, -gap_rail, y_top_1, "+")
            layout.add_rect(l_idx, total_core_w + gap_rail, 0.0, total_core_w + gap_rail + w, y_top_1, "-")
            if pad_w > w:
                half_p = 0.5 * pad_w
                for cy in tab_ys:
                    layout.add_rect(l_idx, -(pad_w + gap_rail), cy - half_p, -gap_rail, cy + half_p, "+")
                    layout.add_rect(l_idx, total_core_w + gap_rail, cy - half_p, total_core_w + gap_rail + pad_w, cy + half_p, "-")
            bot_x0 = -(w + gap_rail) if bot_t == "+" else 0.0
            bot_x1 = (total_core_w + gap_rail + w) if bot_t == "-" else total_core_w
            top_x0 = -(w + gap_rail) if top_t == "+" else 0.0
            top_x1 = (total_core_w + gap_rail + w) if top_t == "-" else total_core_w
        else:
            bot_x0, bot_x1 = 0.0, total_core_w
            top_x0, top_x1 = 0.0, total_core_w

        layout.add_rect(l_idx, bot_x0, 0.0, bot_x1, w, bot_t)
        layout.add_rect(l_idx, top_x0, y_top_1 - w, top_x1, y_top_1, top_t)

        # Pack layer at its own native pitch while spanning exact total_core_w
        nf_l = max(4, int((total_core_w - w + 1e-9) // pitch) + 1)
        if n_layers > 1 and (nf_l % 2 == 1):
            nf_l -= 1
        eff_pitch = (total_core_w - w) / max(1, nf_l - 1)
        for k in range(nf_l):
            fx0 = k * eff_pitch
            fx1 = fx0 + w
            is_bot = (k % 2 == 1) if n_layers > 1 else (k % 2 == 0)
            if is_bot:
                layout.add_rect(l_idx, fx0, w, fx1, y_top_1 - w - s, bot_t)
            else:
                layout.add_rect(l_idx, fx0, w + s, fx1, y_top_1 - w, top_t)

    if add_vias and n_layers > 1:
        for lower_idx in range(n_layers - 1):
            v_rule = stackup.via_between(lower_idx)
            if v_rule is None:
                continue
            for cy in tab_ys:
                layout.add_via(lower_idx, -(gap_rail + 0.5 * pad_w), cy, v_rule.size_um, "+")
                layout.add_via(lower_idx, total_core_w + gap_rail + 0.5 * pad_w, cy, v_rule.size_um, "-")

    if n_layers > 1:
        layout.ports = [
            Port(name="P_plus", terminal="+", layer_idx=0, x=-(gap_rail + 0.5 * pad_w), y=0.5 * y_top_1),
            Port(name="P_minus", terminal="-", layer_idx=0, x=total_core_w + gap_rail + 0.5 * pad_w, y=0.5 * y_top_1),
        ]
    else:
        layout.ports = [
            Port(name="P_plus", terminal="+", layer_idx=0, x=0.5 * total_core_w, y=0.5 * w_top),
            Port(name="P_minus", terminal="-", layer_idx=0, x=0.5 * total_core_w, y=y_top_1 - 0.5 * w_top),
        ]
    return layout
