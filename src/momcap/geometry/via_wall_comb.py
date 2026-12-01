"""3D cross-layer via-wall MOM capacitor generator.

Uses M1-VIA1-M2-VIA2-M3 vertical electrode walls throughout the entire active
core so VIA1 and VIA2 sidewalls contribute lateral capacitance through the ILD.
"""

from __future__ import annotations

from momcap.geometry.base import CapacitorLayout
from momcap.geometry.fingers import generate_finger_mom
from momcap.stackup import StackupConfig


def generate_via_wall_comb_mom(
    stackup: StackupConfig,
    num_fingers: int = 12,
    finger_length_um: float = 10.0,
    finger_spacing_um: float | None = None,
    add_vias: bool = True,
    name: str | None = None,
) -> CapacitorLayout:
    """Generate a 1-to-3-layer 3D via-wall MOM capacitor with core VIA1/VIA2 pillars."""
    n_layers = stackup.num_layers
    w_min = max(l.min_width_um for l in stackup.layers)
    s = max(l.min_spacing_um for l in stackup.layers) if finger_spacing_um is None else finger_spacing_um

    pad_w = w_min
    min_via_pitch = 2.0 * w_min
    if add_vias and n_layers > 1 and stackup.vias:
        for via in stackup.vias:
            pad_w = max(pad_w, via.size_um + 2.0 * via.min_enclosure_um)
            min_via_pitch = max(min_via_pitch, via.size_um + via.min_spacing_um)

    layout = generate_finger_mom(
        stackup=stackup,
        num_fingers=num_fingers,
        finger_length_um=finger_length_um,
        finger_width_um=pad_w,
        finger_spacing_um=s,
        bus_width_um=max(pad_w, 2.0 * w_min),
        z_mode="aligned",
        add_vias=add_vias,
        name=name or f"via_wall_comb_{n_layers}L_N{num_fingers}",
    )
    layout.metadata["topology"] = "via_wall_comb"

    if add_vias and n_layers > 1 and stackup.vias:
        bus_w = max(pad_w, 2.0 * w_min)
        pitch = pad_w + s
        via_pitch = min_via_pitch + 0.005
        y_bot_bus_1 = bus_w
        y_finger_1 = y_bot_bus_1 + finger_length_um
        y_top_bus_0 = y_finger_1 + s

        for k in range(num_fingers):
            cx = k * pitch + 0.5 * pad_w
            is_bot = (k % 2 == 0)
            term = "+" if is_bot else "-"
            y_start = max(
                (y_bot_bus_1 + 0.5 * pad_w) if is_bot else (y_bot_bus_1 + s + 0.5 * pad_w),
                0.5 * bus_w + via_pitch,
            )
            y_end = min(
                (y_finger_1 - 0.5 * pad_w) if is_bot else (y_top_bus_0 - 0.5 * pad_w),
                y_top_bus_0 + 0.5 * bus_w - via_pitch,
            )
            y = y_start
            while y <= y_end + 1e-9:
                for lower_idx in range(n_layers - 1):
                    v_rule = stackup.via_between(lower_idx)
                    if v_rule is not None:
                        layout.add_via(lower_idx, cx, y, v_rule.size_um, term)
                y += via_pitch

    return layout
