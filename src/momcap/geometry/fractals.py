"""1-to-3-layer fractal MOM capacitor generators (Hilbert, Peano, Cross-Fractal)."""

from __future__ import annotations

from collections import deque
from typing import Literal

import numpy as np

from momcap.geometry.base import CapacitorLayout, Port
from momcap.stackup import StackupConfig

FractalZMode = Literal["aligned", "alternating", "rotated"]


def _hilbert_d2xy(n: int, d: int) -> tuple[int, int]:
    """Convert 1D Hilbert index `d` to 2D (x, y) on an n x n grid (n = 2^order)."""
    x = 0
    y = 0
    s = 1
    t = d
    while s < n:
        rx = 1 & (t // 2)
        ry = 1 & (t ^ rx)
        if ry == 0:
            if rx == 1:
                x = s - 1 - x
                y = s - 1 - y
            x, y = y, x
        x += s * rx
        y += s * ry
        t //= 4
        s *= 2
    return x, y


def _peano_points(order: int) -> list[tuple[int, int]]:
    """Generate 2D points of a Peano space-filling curve on a 3^order x 3^order grid."""
    pts: list[tuple[int, int]] = [(0, 0)]
    for _ in range(order):
        n = int(round(len(pts) ** 0.5))
        new_pts: list[tuple[int, int]] = []
        for bx in range(3):
            ys = range(3) if bx % 2 == 0 else range(2, -1, -1)
            for by in ys:
                flip_x = (by % 2 == 1)
                flip_y = (bx % 2 == 1)
                for px, py in pts:
                    qx = (n - 1 - px) if flip_x else px
                    qy = (n - 1 - py) if flip_y else py
                    new_pts.append((bx * n + qx, by * n + qy))
        pts = new_pts
    return pts


def _build_complementary_curve_layer(
    curve_pts: list[tuple[int, int]],
    grid_n: int,
) -> np.ndarray:
    """Build a 2D grid in {1 (+), -1 (-), 0 (empty)} from a simple space-filling path.

    Because the '+' path is a simple tree rooted at the bottom '+' busbar (row 0),
    all remaining cells reachable from the top '-' busbar (row M-1) form a single
    connected '-' component with >= 1 cell spacing everywhere.
    """
    # Embedded grid size: each curve cell (cx, cy) maps to (2*cx + 2, 2*cy + 2)
    # with 1-cell spacing walls between '+' and '-'
    m = 2 * grid_n + 3
    grid = np.zeros((m, m), dtype=np.int8)

    # Mark '+' path on (2*cx + 2, 2*cy + 2) and bridges between consecutive points
    for i, (cx, cy) in enumerate(curve_pts):
        gx, gy = 2 * cx + 2, 2 * cy + 2
        grid[gy, gx] = 1
        if i > 0:
            px, py = curve_pts[i - 1]
            pgx, pgy = 2 * px + 2, 2 * py + 2
            grid[(gy + pgy) // 2, (gx + pgx) // 2] = 1

    # Root '+' at the bottom busbar (y = 0) via (gx_start, 1)
    sx, sy = curve_pts[0]
    grid[1, 2 * sx + 2] = 1
    grid[0, :] = 1
    # Leave a 1-cell gap at top-left/right? No, row 0 is '+', row 1 is empty except (2*sx+2, 1)
    # So '-' cannot touch row 0.

    # Flood-fill '-' from top busbar (y = m - 1) on all cells not 8-adjacent to '+'
    # Wait: on a 4-connected grid, to guarantee >= 1 cell gap (even diagonally or orthogonally)
    # between '+' and '-', we forbid '-' from any cell within Chebyshev distance 1 of '+'.
    plus_mask = (grid == 1)
    blocked = plus_mask.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            ys = slice(max(0, dy), m + min(0, dy))
            xs = slice(max(0, dx), m + min(0, dx))
            bys = slice(max(0, -dy), m + min(0, -dy))
            bxs = slice(max(0, -dx), m + min(0, -dx))
            blocked[ys, xs] |= plus_mask[bys, bxs]

    # Top row (y = m - 1) is '-' busbar
    grid[m - 1, :] = -1
    q: deque[tuple[int, int]] = deque()
    for x in range(m):
        if not blocked[m - 1, x]:
            q.append((m - 1, x))

    while q:
        y, x = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < m and 0 <= nx < m and not blocked[ny, nx] and grid[ny, nx] == 0:
                grid[ny, nx] = -1
                q.append((ny, nx))

    return grid


def _stack_fractal_layers(
    base_2d: np.ndarray,
    stackup: StackupConfig,
    z_mode: FractalZMode,
    add_vias: bool,
    name: str,
    metadata: dict[str, object],
) -> CapacitorLayout:
    """Replicate/transform a 2D {1, -1, 0} grid across 1-3 layers and convert to CapacitorLayout."""
    n_layers = stackup.num_layers
    m_y, m_x = base_2d.shape

    if n_layers > 1 and z_mode != "aligned":
        # Pad with 2 columns on left ('+' rail at x=0, gap at x=1) and 2 on right (gap at x=m_x+2, '-' rail at x=m_x+3)
        grid_3d = np.zeros((n_layers, m_y, m_x + 4), dtype=np.int8)
        for z in range(n_layers):
            layer_2d = base_2d.copy()
            if z_mode == "alternating" and (z % 2 == 1):
                layer_2d = -layer_2d
            elif z_mode == "rotated" and (z % 2 == 1):
                layer_2d = np.rot90(layer_2d, k=2)
            grid_3d[z, :, 2 : 2 + m_x] = layer_2d
            # Left '+' rail and right '-' rail on all layers
            grid_3d[z, :, 0] = 1
            grid_3d[z, :, m_x + 3] = -1
            # Bridge the layer's '+' row (row 0 or row m_y-1) to '+' rail, and '-' row to '-' rail
            if int(layer_2d[0, 0]) == 1:
                grid_3d[z, 0, 1] = 1
            else:
                grid_3d[z, 0, m_x + 2] = -1
            if int(layer_2d[m_y - 1, 0]) == -1:
                grid_3d[z, m_y - 1, m_x + 2] = -1
            else:
                grid_3d[z, m_y - 1, 1] = 1
    else:
        grid_3d = np.zeros((n_layers, m_y, m_x), dtype=np.int8)
        for z in range(n_layers):
            grid_3d[z] = base_2d.copy()

    # Cell pitch = max(min_width, min_spacing) so every 1-cell feature and 1-cell gap is DRC-clean
    cell_um = max(
        max(l.min_width_um for l in stackup.layers),
        max(l.min_spacing_um for l in stackup.layers),
    )
    if add_vias and stackup.vias:
        for v in stackup.vias:
            cell_um = max(cell_um, v.size_um + 2.0 * v.min_enclosure_um)

    via_size = max((v.size_um for v in stackup.vias), default=0.5 * cell_um)
    layout = CapacitorLayout.from_voxels(
        name=name,
        grid=grid_3d,
        pitch_um=cell_um,
        fill_um=cell_um,
        add_vias=add_vias,
        via_size_um=via_size,
        merge_runs=True,
        metadata=metadata,
    )
    # Remove vias that violate via_spacing by thinning them if needed (already spaced by >= cell_um
    # when every other cell, or if adjacent cells have vias, keep via pitch >= via_size + via_spacing)
    if layout.vias and stackup.vias:
        filtered_vias = []
        for lower_idx in range(n_layers - 1):
            v_rule = stackup.via_between(lower_idx)
            if v_rule is None:
                continue
            min_dist = v_rule.size_um + v_rule.min_spacing_um
            placed: list[tuple[float, float]] = []
            for v in layout.vias:
                if v.lower_idx != lower_idx:
                    continue
                cx = 0.5 * (v.x0 + v.x1)
                cy = 0.5 * (v.y0 + v.y1)
                if all(abs(cx - px) >= min_dist - 1e-9 or abs(cy - py) >= min_dist - 1e-9 for px, py in placed):
                    filtered_vias.append(v)
                    placed.append((cx, cy))
        layout.vias = filtered_vias

    # Update representative ports
    layout.ports = []
    for term, p_name in (("+", "P_plus"), ("-", "P_minus")):
        for r in layout.rects:
            if r.terminal == term:
                layout.ports.append(Port(name=p_name, terminal=term, layer_idx=r.layer_idx, x=r.cx, y=r.cy))
                break

    return layout


def generate_hilbert_mom(
    stackup: StackupConfig,
    order: int = 2,
    z_mode: FractalZMode = "aligned",
    add_vias: bool = True,
    name: str | None = None,
) -> CapacitorLayout:
    """Generate a 1-to-3-layer Hilbert space-filling fractal MOM capacitor (order 1..6)."""
    if not (1 <= order <= 6):
        raise ValueError(f"Hilbert order must be in [1, 6], got {order}")
    n = 2**order
    pts = [_hilbert_d2xy(n, d) for d in range(n * n)]
    base_2d = _build_complementary_curve_layer(pts, n)
    return _stack_fractal_layers(
        base_2d=base_2d,
        stackup=stackup,
        z_mode=z_mode,
        add_vias=add_vias,
        name=name or f"hilbert_{stackup.num_layers}L_{z_mode}_ord{order}",
        metadata={"topology": "hilbert", "order": order, "z_mode": z_mode},
    )


def generate_hilbert_dense_mom(
    stackup: StackupConfig,
    order: int = 4,
    z_mode: FractalZMode = "alternating",
    tab_pitch_um: float = 0.5,
    add_vias: bool = True,
    name: str | None = None,
) -> CapacitorLayout:
    """Generate a dense w_min/s_min-pitch stride-4 interleaved Hilbert MOM capacitor (order 1..5).

    Uses stride-4 embedding so opposite-polarity tracks interleave at the minimum
    BEOL pitch (w_min + s_min) instead of coarsening the core for via enclosures,
    with distributed via-landing tabs placed only on the outer vertical rails.
    """
    if not (1 <= order <= 5):
        raise ValueError(f"Hilbert order must be in [1, 5], got {order}")
    n = 2**order
    pts = [_hilbert_d2xy(n, d) for d in range(n * n)]

    m = 4 * n + 1
    grid = np.zeros((m, m), dtype=np.int8)
    for i, (cx, cy) in enumerate(pts):
        gx, gy = 4 * cx + 2, 4 * cy + 2
        grid[gy, gx] = 1
        if i > 0:
            px, py = pts[i - 1]
            pgx, pgy = 4 * px + 2, 4 * py + 2
            y0, y1 = min(gy, pgy), max(gy, pgy)
            x0, x1 = min(gx, pgx), max(gx, pgx)
            grid[y0 : y1 + 1, x0 : x1 + 1] = 1

    sx, _ = pts[0]
    grid[1, 4 * sx + 2] = 1
    grid[0, :] = 1

    plus_mask = grid == 1
    blocked = plus_mask.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            ys = slice(max(0, dy), m + min(0, dy))
            xs = slice(max(0, dx), m + min(0, dx))
            bys = slice(max(0, -dy), m + min(0, -dy))
            bxs = slice(max(0, -dx), m + min(0, -dx))
            blocked[ys, xs] |= plus_mask[bys, bxs]

    grid[m - 1, :] = -1
    q: deque[tuple[int, int]] = deque((m - 1, x) for x in range(m) if not blocked[m - 1, x])
    while q:
        y, x = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < m and 0 <= nx < m and not blocked[ny, nx] and grid[ny, nx] == 0:
                grid[ny, nx] = -1
                q.append((ny, nx))

    n_layers = stackup.num_layers
    cell_um = max(
        max(l.min_width_um for l in stackup.layers),
        max(l.min_spacing_um for l in stackup.layers),
    )

    if n_layers > 1 and z_mode != "aligned":
        grid_3d = np.zeros((n_layers, m, m + 4), dtype=np.int8)
        for z in range(n_layers):
            layer_2d = grid.copy()
            if z_mode == "alternating" and (z % 2 == 1):
                layer_2d = -layer_2d
            elif z_mode == "rotated" and (z % 2 == 1):
                layer_2d = np.rot90(layer_2d, k=2)
            grid_3d[z, :, 2 : 2 + m] = layer_2d
            if int(layer_2d[0, 0]) == 1:
                grid_3d[z, 0, 1] = 1
            else:
                grid_3d[z, 0, m + 2] = -1
            if int(layer_2d[m - 1, 0]) == -1:
                grid_3d[z, m - 1, m + 2] = -1
            else:
                grid_3d[z, m - 1, 1] = 1
    else:
        grid_3d = np.zeros((n_layers, m, m), dtype=np.int8)
        for z in range(n_layers):
            grid_3d[z] = grid.copy()

    layout = CapacitorLayout.from_voxels(
        name=name or f"hilbert_dense_{n_layers}L_{z_mode}_ord{order}",
        grid=grid_3d,
        pitch_um=cell_um,
        fill_um=cell_um,
        add_vias=False,
        merge_runs=True,
        metadata={"topology": "hilbert_dense", "order": order, "z_mode": z_mode},
    )

    if n_layers > 1:
        total_w = (m + 4) * cell_um if z_mode != "aligned" else m * cell_um
        total_h = m * cell_um
        pad_w = cell_um
        min_via_pitch = 2.0 * cell_um
        v_size = 0.5 * cell_um
        if stackup.vias:
            for v in stackup.vias:
                pad_w = max(pad_w, v.size_um + 2.0 * v.min_enclosure_um)
                min_via_pitch = max(min_via_pitch, v.size_um + v.min_spacing_um)
            v_size = max(v.size_um for v in stackup.vias)

        if z_mode != "aligned":
            for z in range(n_layers):
                layout.add_rect(z, 0.0, 0.0, cell_um, total_h, "+")
                layout.add_rect(z, total_w - cell_um, 0.0, total_w, total_h, "-")

            if add_vias:
                eff_pitch = max(tab_pitch_um, min_via_pitch + 1e-6)
                y_start = 0.5 * pad_w
                y_end = total_h - 0.5 * pad_w
                n_tabs = max(2, int((y_end - y_start) // eff_pitch) + 1)
                step = (y_end - y_start) / max(1, n_tabs - 1)
                tab_ys = [y_start + i * step for i in range(n_tabs)]
                half_p = 0.5 * pad_w
                if pad_w > cell_um:
                    for z in range(n_layers):
                        for cy in tab_ys:
                            layout.add_rect(z, -(pad_w - cell_um), cy - half_p, cell_um, cy + half_p, "+")
                            layout.add_rect(z, total_w - cell_um, cy - half_p, total_w + (pad_w - cell_um), cy + half_p, "-")
                for lower_idx in range(n_layers - 1):
                    for cy in tab_ys:
                        layout.add_via(lower_idx, cell_um - half_p, cy, v_size, "+")
                        layout.add_via(lower_idx, total_w - cell_um + half_p, cy, v_size, "-")
        elif add_vias:
            # Aligned mode: place distributed via tabs along bottom '+' busbar (y=0) and top '-' busbar (y=total_h)
            eff_pitch = max(tab_pitch_um, min_via_pitch + 1e-6)
            x_start = 0.5 * pad_w
            x_end = total_w - 0.5 * pad_w
            n_tabs = max(2, int((x_end - x_start) // eff_pitch) + 1)
            step = (x_end - x_start) / max(1, n_tabs - 1)
            tab_xs = [x_start + i * step for i in range(n_tabs)]
            half_p = 0.5 * pad_w
            if pad_w > cell_um:
                for z in range(n_layers):
                    layout.add_rect(z, 0.0, -(pad_w - cell_um), total_w, cell_um, "+")
                    layout.add_rect(z, 0.0, total_h - cell_um, total_w, total_h + (pad_w - cell_um), "-")
            for lower_idx in range(n_layers - 1):
                for cx in tab_xs:
                    layout.add_via(lower_idx, cx, cell_um - half_p, v_size, "+")
                    layout.add_via(lower_idx, cx, total_h - cell_um + half_p, v_size, "-")

    layout.ports = []
    for term, p_name in (("+", "P_plus"), ("-", "P_minus")):
        for r in layout.rects:
            if r.terminal == term:
                layout.ports.append(Port(name=p_name, terminal=term, layer_idx=r.layer_idx, x=r.cx, y=r.cy))
                break

    return layout


def generate_hilbert_woven_mom(
    stackup: StackupConfig,
    size_cells: int = 33,
    tab_pitch_um: float = 0.5,
    add_vias: bool = True,
    name: str | None = None,
) -> CapacitorLayout:
    """Generate a 1-to-3-layer 3D interwoven fractal-weave MOM capacitor at w_min/s_min pitch.

    Interweaves 3 layers at minimum BEOL pitch (w_min + s_min):
    - Layer 0 (M1): horizontal alternating '+' / '-' tracks
    - Layer 1 (M2): 90-degree rotated (vertical) alternating '+' / '-' tracks
    - Layer 2 (M3): polarity-inverted horizontal tracks relative to M1
    Connected via continuous outer '+' / '-' rails with distributed multi-tab vias.
    """
    if size_cells < 9:
        raise ValueError("size_cells must be >= 9")
    m = size_cells if size_cells % 2 == 1 else size_cells + 1
    n_layers = stackup.num_layers
    cell_um = max(
        max(l.min_width_um for l in stackup.layers),
        max(l.min_spacing_um for l in stackup.layers),
    )

    grid_3d = np.zeros((n_layers, m, m + 4), dtype=np.int8)
    for z in range(n_layers):
        l2d = np.zeros((m, m), dtype=np.int8)
        if z % 2 == 0:
            # Horizontal alternating tracks; layer 2 (M3) is polarity-inverted vs layer 0 (M1)
            invert = (z == 2)
            for idx, y in enumerate(range(0, m, 2)):
                pol = 1 if ((idx + (1 if invert else 0)) % 2 == 0) else -1
                if pol == 1:
                    l2d[y, 0 : m - 2] = 1
                else:
                    l2d[y, 2:m] = -1
            # Connect '+' rows to left rail (col 1) and '-' rows to right rail (col m+2)
            for y in range(0, m, 2):
                if int(l2d[y, 0]) == 1:
                    grid_3d[z, y, 1] = 1
                if int(l2d[y, m - 1]) == -1:
                    grid_3d[z, y, m + 2] = -1
        else:
            # Layer 1 (M2): 90-degree rotated (vertical) alternating tracks
            l2d[0, 0 : m - 2] = 1
            l2d[m - 1, 2:m] = -1
            grid_3d[z, 0, 1] = 1
            grid_3d[z, m - 1, m + 2] = -1
            for idx, x in enumerate(range(2, m - 2, 2)):
                if idx % 2 == 0:
                    l2d[0 : m - 2, x] = 1
                else:
                    l2d[2:m, x] = -1
        grid_3d[z, :, 2 : 2 + m] = l2d

    layout = CapacitorLayout.from_voxels(
        name=name or f"hilbert_woven_{n_layers}L_m{m}",
        grid=grid_3d,
        pitch_um=cell_um,
        fill_um=cell_um,
        add_vias=False,
        merge_runs=True,
        metadata={"topology": "hilbert_woven", "size_cells": m},
    )

    total_w = (m + 4) * cell_um
    total_h = m * cell_um
    pad_w = cell_um
    if add_vias and n_layers > 1 and stackup.vias:
        for v in stackup.vias:
            pad_w = max(pad_w, v.size_um + 2.0 * v.min_enclosure_um)

    for z in range(n_layers):
        layout.add_rect(z, -(pad_w - cell_um), 0.0, cell_um, total_h, "+")
        layout.add_rect(z, (m + 3) * cell_um, 0.0, total_w + (pad_w - cell_um), total_h, "-")

    if add_vias and n_layers > 1:
        min_via_pitch = 2.0 * cell_um
        v_size = 0.5 * cell_um
        if stackup.vias:
            for v in stackup.vias:
                min_via_pitch = max(min_via_pitch, v.size_um + v.min_spacing_um)
            v_size = max(v.size_um for v in stackup.vias)

        eff_pitch = max(tab_pitch_um, min_via_pitch + 1e-6)
        y_start = 0.5 * pad_w
        y_end = total_h - 0.5 * pad_w
        n_tabs = max(2, int((y_end - y_start) // eff_pitch) + 1)
        step = (y_end - y_start) / max(1, n_tabs - 1)
        tab_ys = [y_start + i * step for i in range(n_tabs)]
        half_p = 0.5 * pad_w
        for lower_idx in range(n_layers - 1):
            for cy in tab_ys:
                layout.add_via(lower_idx, cell_um - half_p, cy, v_size, "+")
                layout.add_via(lower_idx, total_w - cell_um + half_p, cy, v_size, "-")

    layout.ports = [
        Port(name="P_plus", terminal="+", layer_idx=0, x=0.5 * cell_um, y=0.5 * total_h),
        Port(name="P_minus", terminal="-", layer_idx=0, x=total_w - 0.5 * cell_um, y=0.5 * total_h),
    ]
    return layout


def generate_peano_mom(
    stackup: StackupConfig,
    order: int = 1,
    z_mode: FractalZMode = "aligned",
    add_vias: bool = True,
    name: str | None = None,
) -> CapacitorLayout:
    """Generate a 1-to-3-layer Peano space-filling fractal MOM capacitor (order 1..4)."""
    if not (1 <= order <= 4):
        raise ValueError(f"Peano order must be in [1, 4], got {order}")
    n = 3**order
    pts = _peano_points(order)
    base_2d = _build_complementary_curve_layer(pts, n)
    return _stack_fractal_layers(
        base_2d=base_2d,
        stackup=stackup,
        z_mode=z_mode,
        add_vias=add_vias,
        name=name or f"peano_{stackup.num_layers}L_{z_mode}_ord{order}",
        metadata={"topology": "peano", "order": order, "z_mode": z_mode},
    )


def generate_cross_fractal_mom(
    stackup: StackupConfig,
    depth: int = 2,
    z_mode: FractalZMode = "aligned",
    add_vias: bool = True,
    name: str | None = None,
) -> CapacitorLayout:
    """Generate a 1-to-3-layer recursive Cross-Fractal (Samavati-style) MOM capacitor (depth 1..5).

    Constructs a recursive H/cross tree for '+' rooted at the bottom busbar, and fills
    all non-adjacent complement cells from the top '-' busbar.
    """
    if not (1 <= depth <= 5):
        raise ValueError(f"Cross-fractal depth must be in [1, 5], got {depth}")

    # Grid size scales as 4 * 2^depth + 1 so each recursion level halves cleanly with >= 1-cell gap
    m = 4 * (2**depth) + 1
    grid = np.zeros((m, m), dtype=np.int8)

    def _draw_cross(cx: int, cy: int, arm: int, level: int) -> None:
        if arm < 2 or level <= 0:
            return
        grid[cy, max(1, cx - arm) : min(m - 1, cx + arm + 1)] = 1
        grid[max(1, cy - arm) : min(m - 1, cy + arm + 1), cx] = 1
        if level > 1:
            sub = arm // 2
            if sub >= 2:
                _draw_cross(cx - arm, cy, sub, level - 1)
                _draw_cross(cx + arm, cy, sub, level - 1)
                _draw_cross(cx, cy - arm, sub, level - 1)
                _draw_cross(cx, cy + arm, sub, level - 1)

    center = m // 2
    _draw_cross(center, center, arm=m // 4, level=depth)

    # Connect central '+' cross down to bottom '+' busbar (y = 0)
    grid[0, :] = 1
    grid[1:center, center] = 1

    # Flood-fill '-' from top busbar (y = m - 1) keeping >= 1 cell gap from '+'
    plus_mask = (grid == 1)
    blocked = plus_mask.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            ys = slice(max(0, dy), m + min(0, dy))
            xs = slice(max(0, dx), m + min(0, dx))
            bys = slice(max(0, -dy), m + min(0, -dy))
            bxs = slice(max(0, -dx), m + min(0, -dx))
            blocked[ys, xs] |= plus_mask[bys, bxs]

    grid[m - 1, :] = -1
    q: deque[tuple[int, int]] = deque((m - 1, x) for x in range(m) if not blocked[m - 1, x])
    while q:
        y, x = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < m and 0 <= nx < m and not blocked[ny, nx] and grid[ny, nx] == 0:
                grid[ny, nx] = -1
                q.append((ny, nx))

    return _stack_fractal_layers(
        base_2d=grid,
        stackup=stackup,
        z_mode=z_mode,
        add_vias=add_vias,
        name=name or f"cross_{stackup.num_layers}L_{z_mode}_d{depth}",
        metadata={"topology": "cross_fractal", "depth": depth, "z_mode": z_mode},
    )
