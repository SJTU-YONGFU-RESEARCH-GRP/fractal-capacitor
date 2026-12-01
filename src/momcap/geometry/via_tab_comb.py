"""Via-tab alternating 1-to-3-layer comb MOM capacitor generator.

Uses minimum-width (w_min) horizontal busbars and vertical side rails, placing
via-enclosure landing tabs only at the rail corners, and enforces even finger
count on multi-layer designs so both outer rail-to-finger gaps are active.
"""

from __future__ import annotations

from momcap.geometry.base import CapacitorLayout, Port, Terminal
from momcap.stackup import StackupConfig


def generate_via_tab_comb_mom(
    stackup: StackupConfig,
    num_fingers: int = 12,
    finger_length_um: float = 10.0,
    finger_width_um: float | None = None,
    finger_spacing_um: float | None = None,
    add_vias: bool = True,
    name: str | None = None,
) -> CapacitorLayout:
    """Generate a 1-to-3-layer via-tab alternating comb MOM capacitor."""
    if num_fingers < 2:
        raise ValueError("num_fingers must be >= 2")
    n_layers = stackup.num_layers
    if n_layers > 1 and (num_fingers % 2 == 1):
        num_fingers += 1  # Keep both outer rail-to-finger gaps opposite-polarity

    w = max(l.min_width_um for l in stackup.layers) if finger_width_um is None else finger_width_um
    s = max(l.min_spacing_um for l in stackup.layers) if finger_spacing_um is None else finger_spacing_um
    pitch = w + s

    bus_w = w
    rail_w = w
    pad_w = w
    if add_vias and n_layers > 1 and stackup.vias:
        for via in stackup.vias:
            pad_w = max(pad_w, via.size_um + 2.0 * via.min_enclosure_um)

    total_core_w = (num_fingers - 1) * pitch + w
    gap = s
    y_bot_0 = 0.0
    y_bot_1 = bus_w
    y_finger_0 = y_bot_1
    y_finger_1 = y_finger_0 + finger_length_um
    y_top_0 = y_finger_1 + gap
    y_top_1 = y_top_0 + bus_w

    layout = CapacitorLayout(
        name=name or f"via_tab_comb_{n_layers}L_N{num_fingers}",
        num_layers=n_layers,
        metadata={
            "topology": "via_tab_comb",
            "num_fingers": num_fingers,
            "finger_length_um": finger_length_um,
            "finger_width_um": w,
            "finger_spacing_um": s,
        },
    )

    for l_idx in range(n_layers):
        invert = (l_idx % 2 == 1)
        bot_term: Terminal = "-" if invert else "+"
        top_term: Terminal = "+" if invert else "-"

        if n_layers > 1:
            # Minimum-width vertical rails
            layout.add_rect(l_idx, -(rail_w + gap), y_bot_0, -gap, y_top_1, "+")
            layout.add_rect(l_idx, total_core_w + gap, y_bot_0, total_core_w + gap + rail_w, y_top_1, "-")

            # Corner via-landing tabs extending outward so core spacing stays s_min
            if pad_w > rail_w:
                layout.add_rect(l_idx, -(pad_w + gap), y_bot_0, -gap, y_bot_0 + pad_w, "+")
                layout.add_rect(l_idx, -(pad_w + gap), y_top_1 - pad_w, -gap, y_top_1, "+")
                layout.add_rect(l_idx, total_core_w + gap, y_bot_0, total_core_w + gap + pad_w, y_bot_0 + pad_w, "-")
                layout.add_rect(l_idx, total_core_w + gap, y_top_1 - pad_w, total_core_w + gap + pad_w, y_top_1, "-")

            bot_x0 = -(rail_w + gap) if bot_term == "+" else 0.0
            bot_x1 = (total_core_w + gap + rail_w) if bot_term == "-" else total_core_w
            top_x0 = -(rail_w + gap) if top_term == "+" else 0.0
            top_x1 = (total_core_w + gap + rail_w) if top_term == "-" else total_core_w
        else:
            bot_x0, bot_x1 = 0.0, total_core_w
            top_x0, top_x1 = 0.0, total_core_w

        layout.add_rect(l_idx, bot_x0, y_bot_0, bot_x1, y_bot_1, bot_term)
        layout.add_rect(l_idx, top_x0, y_top_0, top_x1, y_top_1, top_term)

        for k in range(num_fingers):
            fx0 = k * pitch
            fx1 = fx0 + w
            is_bot = (k % 2 == 1) if n_layers > 1 else (k % 2 == 0)
            if is_bot:
                layout.add_rect(l_idx, fx0, y_bot_1, fx1, y_finger_1, bot_term)
            else:
                layout.add_rect(l_idx, fx0, y_finger_0 + gap, fx1, y_top_0, top_term)

    if add_vias and n_layers > 1:
        for lower_idx in range(n_layers - 1):
            via_rule = stackup.via_between(lower_idx)
            if via_rule is None:
                continue
            v_size = via_rule.size_um
            left_cx = -(gap + 0.5 * pad_w)
            right_cx = total_core_w + gap + 0.5 * pad_w
            for cy in (y_bot_0 + 0.5 * pad_w, y_top_1 - 0.5 * pad_w):
                layout.add_via(lower_idx, left_cx, cy, v_size, "+")
                layout.add_via(lower_idx, right_cx, cy, v_size, "-")

    if n_layers > 1:
        layout.ports = [
            Port(name="P_plus", terminal="+", layer_idx=0, x=-(gap + 0.5 * rail_w), y=0.5 * (y_bot_0 + y_top_1)),
            Port(name="P_minus", terminal="-", layer_idx=0, x=total_core_w + gap + 0.5 * rail_w, y=0.5 * (y_bot_0 + y_top_1)),
        ]
    else:
        layout.ports = [
            Port(name="P_plus", terminal="+", layer_idx=0, x=0.5 * total_core_w, y=0.5 * bus_w),
            Port(name="P_minus", terminal="-", layer_idx=0, x=0.5 * total_core_w, y=0.5 * (y_top_0 + y_top_1)),
        ]

    return layout
