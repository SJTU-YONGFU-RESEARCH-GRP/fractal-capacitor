"""1-to-3-layer parameterized interdigitated finger MOM capacitor generator."""

from __future__ import annotations

from typing import Literal

from momcap.geometry.base import CapacitorLayout, Port, Terminal
from momcap.stackup import StackupConfig

ZMode = Literal["aligned", "alternating", "staggered"]


def generate_finger_mom(
    stackup: StackupConfig,
    num_fingers: int = 12,
    finger_length_um: float = 10.0,
    finger_width_um: float | None = None,
    finger_spacing_um: float | None = None,
    bus_width_um: float | None = None,
    z_mode: ZMode = "aligned",
    add_vias: bool = True,
    name: str | None = None,
) -> CapacitorLayout:
    """Generate a 1-to-3-layer interdigitated finger MOM capacitor.

    Modes:
    - `aligned`: same polarity stacked across layers + via-strapped on busbars (max C_lat, min R_s).
    - `alternating`: opposite polarity on adjacent layers (adds vertical C_area).
    - `staggered`: half-pitch x-offset on odd layers (maximizes diagonal C_fringe).
    """
    if num_fingers < 2:
        raise ValueError("num_fingers must be >= 2")
    n_layers = stackup.num_layers

    max_w_min = max(layer.min_width_um for layer in stackup.layers)
    max_s_min = max(layer.min_spacing_um for layer in stackup.layers)

    w = max_w_min if finger_width_um is None else finger_width_um
    s = max_s_min if finger_spacing_um is None else finger_spacing_um
    if w < max_w_min - 1e-9 or s < max_s_min - 1e-9:
        raise ValueError(
            f"finger_width ({w}) or spacing ({s}) violates stackup minimums ({max_w_min}, {max_s_min})"
        )

    # Busbar width must enclose vias if vias are enabled
    min_bus = w
    if add_vias and stackup.vias:
        for via in stackup.vias:
            min_bus = max(min_bus, via.size_um + 2.0 * via.min_enclosure_um)
    bus_w = max(min_bus, 2.0 * w) if bus_width_um is None else max(bus_width_um, min_bus)

    pitch = w + s
    total_w = (num_fingers - 1) * pitch + w
    if z_mode == "staggered" and n_layers > 1:
        total_w += 0.5 * pitch

    gap = s  # end-of-finger to opposite busbar clearance
    y_bot_bus_0 = 0.0
    y_bot_bus_1 = bus_w
    y_finger_0 = y_bot_bus_1
    y_finger_1 = y_finger_0 + finger_length_um
    y_top_bus_0 = y_finger_1 + gap
    y_top_bus_1 = y_top_bus_0 + bus_w

    # Note: bottom busbar is '+' (or flipped in alternating), top busbar is '-'
    layout_name = name or f"fingers_{n_layers}L_{z_mode}_N{num_fingers}"
    layout = CapacitorLayout(
        name=layout_name,
        num_layers=n_layers,
        metadata={
            "topology": "fingers",
            "z_mode": z_mode,
            "num_fingers": num_fingers,
            "finger_length_um": finger_length_um,
            "finger_width_um": w,
            "finger_spacing_um": s,
        },
    )

    for l_idx in range(n_layers):
        invert = z_mode == "alternating" and (l_idx % 2 == 1)
        bot_term: Terminal = "-" if invert else "+"
        top_term: Terminal = "+" if invert else "-"
        x_offset = 0.5 * pitch if (z_mode == "staggered" and l_idx % 2 == 1) else 0.0

        # Bottom and top busbars; in alternating mode, extend to the matching side rail
        bot_x0 = -(bus_w + gap) if (z_mode == "alternating" and n_layers > 1 and bot_term == "+") else 0.0
        bot_x1 = (total_w + gap + bus_w) if (z_mode == "alternating" and n_layers > 1 and bot_term == "-") else total_w
        top_x0 = -(bus_w + gap) if (z_mode == "alternating" and n_layers > 1 and top_term == "+") else 0.0
        top_x1 = (total_w + gap + bus_w) if (z_mode == "alternating" and n_layers > 1 and top_term == "-") else total_w

        layout.add_rect(l_idx, bot_x0, y_bot_bus_0, bot_x1, y_bot_bus_1, bot_term)
        layout.add_rect(l_idx, top_x0, y_top_bus_0, top_x1, y_top_bus_1, top_term)

        if z_mode == "alternating" and n_layers > 1:
            # Left '+' rail and right '-' rail connect alternating layers with vias
            layout.add_rect(l_idx, -(bus_w + gap), y_bot_bus_0, -gap, y_top_bus_1, "+")
            layout.add_rect(l_idx, total_w + gap, y_bot_bus_0, total_w + gap + bus_w, y_top_bus_1, "-")

        for k in range(num_fingers):
            fx0 = x_offset + k * pitch
            fx1 = fx0 + w
            is_bot = (k % 2 == 0)
            if is_bot:
                layout.add_rect(l_idx, fx0, y_bot_bus_1, fx1, y_finger_1, bot_term)
            else:
                layout.add_rect(l_idx, fx0, y_finger_0 + gap, fx1, y_top_bus_0, top_term)

    # Place busbar vias where adjacent layers share the same terminal
    if add_vias and n_layers > 1:
        for lower_idx in range(n_layers - 1):
            via_rule = stackup.via_between(lower_idx)
            if via_rule is None:
                continue
            v_size = via_rule.size_um
            v_pitch = v_size + via_rule.min_spacing_um
            margin = via_rule.min_enclosure_um + 0.5 * v_size
            if z_mode == "alternating":
                # Place vias along the left '+' rail and right '-' rail
                rail_h = y_top_bus_1 - y_bot_bus_0
                n_vias = max(1, int((rail_h - 2.0 * margin) // v_pitch) + 1)
                left_cx = -(gap + 0.5 * bus_w)
                right_cx = total_w + gap + 0.5 * bus_w
                for idx_v in range(n_vias):
                    vy = y_bot_bus_0 + margin + idx_v * v_pitch
                    if vy + 0.5 * v_size > y_top_bus_1 - via_rule.min_enclosure_um + 1e-9:
                        break
                    layout.add_via(lower_idx, left_cx, vy, v_size, "+")
                    layout.add_via(lower_idx, right_cx, vy, v_size, "-")
            else:
                if total_w < 2.0 * margin:
                    continue
                n_vias = max(1, int((total_w - 2.0 * margin) // v_pitch) + 1)
                for idx_v in range(n_vias):
                    vx = margin + idx_v * v_pitch
                    if vx + 0.5 * v_size > total_w - via_rule.min_enclosure_um + 1e-9:
                        break
                    layout.add_via(lower_idx, vx, 0.5 * (y_bot_bus_0 + y_bot_bus_1), v_size, "+")
                    layout.add_via(lower_idx, vx, 0.5 * (y_top_bus_0 + y_top_bus_1), v_size, "-")

    # Add ports on layer 0 (or layer 0 + 1 if alternating)
    layout.ports.append(Port(name="P_plus", terminal="+", layer_idx=0, x=0.5 * total_w, y=0.5 * bus_w))
    if z_mode == "alternating" and n_layers > 1:
        # In alternating mode, layer 0 top busbar is '-', layer 1 bottom busbar is '-', etc.
        # Keep '+' and '-' ports clearly accessible
        layout.ports.append(
            Port(name="P_minus", terminal="-", layer_idx=0, x=0.5 * total_w, y=0.5 * (y_top_bus_0 + y_top_bus_1))
        )
    else:
        layout.ports.append(
            Port(name="P_minus", terminal="-", layer_idx=0, x=0.5 * total_w, y=0.5 * (y_top_bus_0 + y_top_bus_1))
        )

    return layout
