"""KAUST-inspired complementary interlocking Hilbert-tree MOM capacitor generator.

Implements the interlocking tree-fractal layout from Elshurafa et al. (KAUST):
a central horizontal Signal ('+') spine and an outer Ground ('-') frame
interlock via complementary w_min/s_min branches with zero core vias,
alternating polarity across M1-M3 via dense-tab side rails for 3D coupling.
"""

from __future__ import annotations

import numpy as np

from momcap.geometry.base import CapacitorLayout, Port
from momcap.stackup import StackupConfig


def generate_kaust_fractal_tree_mom(
    stackup: StackupConfig,
    size_um: float = 10.0,
    add_vias: bool = True,
    name: str | None = None,
) -> CapacitorLayout:
    """Generate a 1-to-3-layer KAUST complementary interlocking Hilbert-tree capacitor."""
    if size_um < 2.0:
        raise ValueError("size_um must be >= 2.0")
    n_layers = stackup.num_layers
    w_top = max(l.min_width_um for l in stackup.layers)
    s_top = max(l.min_spacing_um for l in stackup.layers)
    cell_um = max(w_top, s_top)

    pad_w = w_top
    min_via_pitch = 2.0 * w_top
    if add_vias and n_layers > 1 and stackup.vias:
        pad_w = max(w_top, *(v.size_um + 2.0 * v.min_enclosure_um for v in stackup.vias))
        min_via_pitch = max(min_via_pitch, *(v.size_um + v.min_spacing_um for v in stackup.vias))

    rail_overhead = 2.0 * (pad_w + s_top) if n_layers > 1 else 0.0
    core_target = max(2.0, size_um - rail_overhead)

    hw = 8
    nx_blocks = max(1, int(round((core_target / cell_um + 1) / (4 * hw))))
    ny_blocks = max(2, int(round((size_um / cell_um + 1) / 8)))
    nx = 2 * hw * nx_blocks + 1
    ny = 4 * ny_blocks + 1
    vox_h = 2 * ny - 1
    vox_w = 2 * nx - 1

    def make_layer_vox(invert: bool) -> np.ndarray:
        vox = np.zeros((vox_h, vox_w), dtype=np.int8)
        p_spine = -1 if invert else 1
        p_frame = 1 if invert else -1

        def add_edge(x0: int, y0: int, x1: int, y1: int, val: int) -> None:
            vx0, vy0 = 2 * x0, 2 * y0
            vx1, vy1 = 2 * x1, 2 * y1
            vox[min(vy0, vy1) : max(vy0, vy1) + 1, min(vx0, vx1) : max(vx0, vx1) + 1] = val

        mid_y = 2 * ny_blocks
        if not invert:
            for x in range(nx - 2):
                add_edge(x, mid_y, x + 1, mid_y, p_spine)
        else:
            for x in range(1, nx - 1):
                add_edge(x, mid_y, x + 1, mid_y, p_spine)

        for x in range(nx - 1):
            add_edge(x, 0, x + 1, 0, p_frame)
            add_edge(x, ny - 1, x + 1, ny - 1, p_frame)

        if not invert:
            for y in range(ny - 1):
                add_edge(nx - 1, y, nx - 1, y + 1, p_frame)
            for y in range(mid_y - 1):
                add_edge(0, y, 0, y + 1, p_frame)
            for y in range(mid_y + 1, ny - 1):
                add_edge(0, y, 0, y + 1, p_frame)
        else:
            for y in range(ny - 1):
                add_edge(0, y, 0, y + 1, p_frame)
            for y in range(mid_y - 1):
                add_edge(nx - 1, y, nx - 1, y + 1, p_frame)
            for y in range(mid_y + 1, ny - 1):
                add_edge(nx - 1, y, nx - 1, y + 1, p_frame)

        for bx in range(nx_blocks):
            x0 = 2 * hw * bx
            xm = x0 + hw
            xr = x0 + 2 * hw
            for sgn in (1, -1):
                for dy in range(2 * ny_blocks - 1):
                    add_edge(xm, mid_y + sgn * dy, xm, mid_y + sgn * (dy + 1), p_spine)
                if bx > 0:
                    for dy in range(1, 2 * ny_blocks):
                        add_edge(x0, mid_y + sgn * dy, x0, mid_y + sgn * (dy + 1), p_frame)
                for row in range(1, 2 * ny_blocks):
                    yc = mid_y + sgn * row
                    if row % 2 == 1:
                        if bx > 0 or row > 1 or invert:
                            add_edge(x0, yc, xm - 1, yc, p_frame)
                        if bx < nx_blocks - 1 or row > 1 or (not invert):
                            add_edge(xr, yc, xm + 1, yc, p_frame)
                    else:
                        add_edge(xm, yc, x0 + 1, yc, p_spine)
                        add_edge(xm, yc, xr - 1, yc, p_spine)
        return vox

    grid_3d = np.stack([make_layer_vox(l_idx % 2 == 1) for l_idx in range(n_layers)], axis=0)
    layout = CapacitorLayout.from_voxels(
        name=name or f"kaust_fractal_tree_{n_layers}L_S{int(round(size_um))}",
        grid=grid_3d,
        pitch_um=cell_um,
        fill_um=cell_um,
        add_vias=False,
        merge_runs=True,
        metadata={"topology": "kaust_fractal_tree", "size_um": size_um},
    )

    core_w = vox_w * cell_um
    core_h = vox_h * cell_um
    if n_layers > 1:
        tab_pitch = max(pad_w + s_top + 1e-3, min_via_pitch + 1e-3)
        n_tabs = max(2, int((core_h - pad_w) // tab_pitch) + 1)
        step = (core_h - pad_w) / max(1, n_tabs - 1)
        tab_ys = [0.5 * pad_w + i * step for i in range(n_tabs)]
        half_p = 0.5 * pad_w
        mid_cy = (2 * (2 * ny_blocks) + 0.5) * cell_um
        tab_ys = [cy for cy in tab_ys if abs(cy - mid_cy) >= half_p + 0.5 * cell_um + s_top + 1e-3]
        for l_idx in range(n_layers):
            invert = (l_idx % 2 == 1)
            layout.add_rect(l_idx, -(w_top + s_top), 0.0, -s_top, core_h, "+")
            layout.add_rect(l_idx, core_w + s_top, 0.0, core_w + s_top + w_top, core_h, "-")
            if pad_w > w_top:
                for cy in tab_ys:
                    layout.add_rect(l_idx, -(pad_w + s_top), cy - half_p, -s_top, cy + half_p, "+")
                    layout.add_rect(l_idx, core_w + s_top, cy - half_p, core_w + s_top + pad_w, cy + half_p, "-")
            if not invert:
                layout.add_rect(l_idx, -s_top, mid_cy - 0.5 * cell_um, 0.0, mid_cy + 0.5 * cell_um, "+")
                layout.add_rect(l_idx, core_w, 0.0, core_w + s_top, core_h, "-")
            else:
                layout.add_rect(l_idx, -s_top, 0.0, 0.0, core_h, "+")
                layout.add_rect(l_idx, core_w, mid_cy - 0.5 * cell_um, core_w + s_top, mid_cy + 0.5 * cell_um, "-")

        if add_vias:
            for lower_idx in range(n_layers - 1):
                v_rule = stackup.via_between(lower_idx)
                if v_rule is None:
                    continue
                for cy in tab_ys:
                    layout.add_via(lower_idx, -(s_top + half_p), cy, v_rule.size_um, "+")
                    layout.add_via(lower_idx, core_w + s_top + half_p, cy, v_rule.size_um, "-")

        layout.ports = [
            Port(name="P_plus", terminal="+", layer_idx=0, x=-(s_top + half_p), y=0.5 * core_h),
            Port(name="P_minus", terminal="-", layer_idx=0, x=core_w + s_top + half_p, y=0.5 * core_h),
        ]
    else:
        layout.ports = [
            Port(
                name="P_plus",
                terminal="+",
                layer_idx=0,
                x=0.5 * cell_um,
                y=2 * (2 * ny_blocks) * cell_um + 0.5 * cell_um,
            ),
            Port(name="P_minus", terminal="-", layer_idx=0, x=core_w - 0.5 * cell_um, y=0.5 * core_h),
        ]
    return layout
