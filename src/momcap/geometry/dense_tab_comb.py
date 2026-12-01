"""Dense-tab alternating 1-to-3-layer comb MOM capacitor generator.

Places via-landing tabs along the minimum-width (w_min) vertical rails at the
tightest DRC-legal tab pitch (pad_w + s_min), maximizing perimeter fringing
and via-array density to achieve peak density/L and ~2x higher Q-factor.
"""

from __future__ import annotations

from momcap.geometry.base import CapacitorLayout
from momcap.geometry.multi_tab_comb import generate_multi_tab_comb_mom
from momcap.stackup import StackupConfig


def generate_dense_tab_comb_mom(
    stackup: StackupConfig,
    num_fingers: int = 12,
    finger_length_um: float = 10.0,
    finger_width_um: float | None = None,
    finger_spacing_um: float | None = None,
    add_vias: bool = True,
    name: str | None = None,
) -> CapacitorLayout:
    """Generate a 1-to-3-layer dense-tab alternating comb MOM capacitor."""
    w = max(l.min_width_um for l in stackup.layers) if finger_width_um is None else finger_width_um
    s = max(l.min_spacing_um for l in stackup.layers) if finger_spacing_um is None else finger_spacing_um
    pad_w = w
    if add_vias and stackup.num_layers > 1 and stackup.vias:
        for via in stackup.vias:
            pad_w = max(pad_w, via.size_um + 2.0 * via.min_enclosure_um)

    # Tightest DRC-legal tab pitch: pad_w + s_min (+ 1 nm margin for float rounding)
    dense_pitch = pad_w + s + 1e-3
    layout = generate_multi_tab_comb_mom(
        stackup=stackup,
        num_fingers=num_fingers,
        finger_length_um=finger_length_um,
        finger_width_um=w,
        finger_spacing_um=s,
        tab_pitch_um=dense_pitch,
        add_vias=add_vias,
        name=name or f"dense_tab_comb_{stackup.num_layers}L_N{num_fingers + (1 if stackup.num_layers > 1 and num_fingers % 2 == 1 else 0)}",
    )
    layout.metadata["topology"] = "dense_tab_comb"
    layout.metadata["tab_pitch_um"] = dense_pitch
    return layout
