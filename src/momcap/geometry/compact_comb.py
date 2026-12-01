"""Compact alternating 1-to-3-layer comb MOM capacitor generator.

Minimizes dead busbar/rail area and ensures outermost fingers have opposite
polarity to adjacent vertical rails so every lateral gap contributes to C_lat.
"""

from __future__ import annotations

from momcap.geometry.base import CapacitorLayout, Port, Terminal
from momcap.stackup import StackupConfig


def generate_compact_comb_mom(
    stackup: StackupConfig,
    num_fingers: int = 12,
    finger_length_um: float = 10.0,
    finger_width_um: float | None = None,
    finger_spacing_um: float | None = None,
    add_vias: bool = True,
    name: str | None = None,
) -> CapacitorLayout:
    """Generate a compact 1-to-3-layer alternating comb MOM capacitor.

    Compared to standard `fingers_alternating`:
    - Horizontal busbars use `min_width` (vias are placed on the vertical side rails).
    - Outermost fingers on each layer are opposite polarity to the adjacent vertical
      rail, turning both rail-to-finger gaps into active C_lat capacitance.
    """
    if num_fingers < 2:
        raise ValueError("num_fingers must be >= 2")
    n_layers = stackup.num_layers

    w = max(l.min_width_um for l in stackup.layers) if finger_width_um is None else finger_width_um
    s = max(l.min_spacing_um for l in stackup.layers) if finger_spacing_um is None else finger_spacing_um
    pitch = w + s

    # Horizontal busbars only need min_width (no vias on horizontal busbars in alternating mode)
    bus_w = w
    # Vertical side rails need via enclosure if n_layers > 1 and add_vias
    rail_w = w
    if add_vias and n_layers > 1 and stackup.vias:
        for via in stackup.vias:
            rail_w = max(rail_w, via.size_um + 2.0 * via.min_enclosure_um)

    total_core_w = (num_fingers - 1) * pitch + w
    gap = s
    y_bot_0 = 0.0
    y_bot_1 = bus_w
    y_finger_0 = y_bot_1
    y_finger_1 = y_finger_0 + finger_length_um
    y_top_0 = y_finger_1 + gap
    y_top_1 = y_top_0 + bus_w

    layout = CapacitorLayout(
        name=name or f"compact_comb_{n_layers}L_N{num_fingers}",
        num_layers=n_layers,
        metadata={
            "topology": "compact_comb",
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
            # Left '+' rail and right '-' rail
            layout.add_rect(l_idx, -(rail_w + gap), y_bot_0, -gap, y_top_1, "+")
            layout.add_rect(l_idx, total_core_w + gap, y_bot_0, total_core_w + gap + rail_w, y_top_1, "-")

            bot_x0 = -(rail_w + gap) if bot_term == "+" else 0.0
            bot_x1 = (total_core_w + gap + rail_w) if bot_term == "-" else total_core_w
            top_x0 = -(rail_w + gap) if top_term == "+" else 0.0
            top_x1 = (total_core_w + gap + rail_w) if top_term == "-" else total_core_w
        else:
            bot_x0, bot_x1 = 0.0, total_core_w
            top_x0, top_x1 = 0.0, total_core_w

        layout.add_rect(l_idx, bot_x0, y_bot_0, bot_x1, y_bot_1, bot_term)
        layout.add_rect(l_idx, top_x0, y_top_0, top_x1, y_top_1, top_term)

        # Start with '-' (top-connected) on k=0 when n_layers > 1 so left '+' rail faces '-' finger!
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
            v_pitch = v_size + via_rule.min_spacing_um
            margin = via_rule.min_enclosure_um + 0.5 * v_size
            rail_h = y_top_1 - y_bot_0
            n_vias = max(1, int((rail_h - 2.0 * margin) // v_pitch) + 1)
            left_cx = -(gap + 0.5 * rail_w)
            right_cx = total_core_w + gap + 0.5 * rail_w
            for idx_v in range(n_vias):
                vy = y_bot_0 + margin + idx_v * v_pitch
                if vy + 0.5 * v_size > y_top_1 - via_rule.min_enclosure_um + 1e-9:
                    break
                layout.add_via(lower_idx, left_cx, vy, v_size, "+")
                layout.add_via(lower_idx, right_cx, vy, v_size, "-")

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
