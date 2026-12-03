"""Declarative topology IR and compiler for 1-to-3-layer MOM capacitors.

Decouples topological exploration from hand-coded Python generator files by
compiling compact JSON/dict specifications (unit-cell tiling with symmetries,
L-system grammars, or Manhattan routing graphs) into DRC-checkable
``CapacitorLayout`` objects.
"""

from __future__ import annotations

import heapq
import json
import math
import random
from collections import deque
from pathlib import Path
from typing import Any

from momcap.geometry.base import CapacitorLayout, Port, Rect, Terminal, Via
from momcap.stackup import StackupConfig


def _snap(val: float, grid: float) -> float:
    return round(val / grid) * grid


def _apply_symmetry(
    cells: list[tuple[int, int, int, Terminal]],
    n: int,
    symmetry: str,
) -> list[tuple[int, int, int, Terminal]]:
    """Expand unit-cell grid coordinates under a 2D symmetry group."""
    out: dict[tuple[int, int, int], Terminal] = {}
    for l_idx, gx, gy, term in cells:
        pts: list[tuple[int, int]] = [(gx, gy)]
        if symmetry in ("mirror_x", "d4"):
            pts.append((n - 1 - gx, gy))
        if symmetry in ("mirror_y", "d4"):
            pts.extend([(px, n - 1 - py) for px, py in list(pts)])
        if symmetry == "c2":
            pts.append((n - 1 - gx, n - 1 - gy))
        if symmetry in ("c4", "d4"):
            rot: list[tuple[int, int]] = []
            for px, py in pts:
                rot.append((py, n - 1 - px))
                rot.append((n - 1 - px, n - 1 - py))
                rot.append((n - 1 - py, px))
            pts.extend(rot)
        for px, py in pts:
            if 0 <= px < n and 0 <= py < n:
                out.setdefault((l_idx, px, py), term)
    return [(l_idx, gx, gy, term) for (l_idx, gx, gy), term in out.items()]


def _compile_unit_cell_tiling(spec: dict[str, Any], stackup: StackupConfig) -> CapacitorLayout:
    """Compile a symmetric 2D/3D unit-cell motif tiled across (nx, ny) cells."""
    n_layers = min(int(spec.get("num_layers", stackup.num_layers)), stackup.num_layers)
    cell_n = max(3, int(spec.get("cell_size", 5)))
    nx = max(1, int(spec.get("nx", 2)))
    ny = max(1, int(spec.get("ny", 2)))
    symmetry = str(spec.get("symmetry", "none"))
    z_invert_odd = bool(spec.get("z_invert_odd", True))
    add_vias = bool(spec.get("add_vias", True))

    w_min = max(l.min_width_um for l in stackup.layers[:n_layers])
    s_min = max(l.min_spacing_um for l in stackup.layers[:n_layers])
    pad_w = w_min
    if add_vias and n_layers > 1 and stackup.vias:
        for v in stackup.vias[: n_layers - 1]:
            pad_w = max(pad_w, v.size_um + 2.0 * v.min_enclosure_um)
    pitch = pad_w + s_min

    raw_cells: list[tuple[int, int, int, Terminal]] = []
    for item in spec.get("cells", []):
        l_idx = int(item.get("layer", 0))
        gx = int(item["x"])
        gy = int(item["y"])
        term: Terminal = item["terminal"]
        if 0 <= l_idx < n_layers and 0 <= gx < cell_n and 0 <= gy < cell_n:
            raw_cells.append((l_idx, gx, gy, term))

    # If layer 0 only is given and replicate_layers is true, broadcast to all layers
    if spec.get("replicate_layers", True):
        l0_cells = [c for c in raw_cells if c[0] == 0]
        for l_idx in range(1, n_layers):
            if not any(c[0] == l_idx for c in raw_cells):
                for _, gx, gy, term in l0_cells:
                    t_eff: Terminal = (
                        ("-" if term == "+" else "+") if (z_invert_odd and l_idx % 2 == 1) else term
                    )
                    raw_cells.append((l_idx, gx, gy, t_eff))

    sym_cells = _apply_symmetry(raw_cells, cell_n, symmetry)

    layout = CapacitorLayout(
        name=str(spec.get("name", f"decl_tiling_{n_layers}L")),
        num_layers=n_layers,
        metadata={"topology": str(spec.get("name", "decl_tiling")), "ir_mode": "unit_cell_tiling"},
    )

    total_gx = nx * cell_n
    total_gy = ny * cell_n
    grid_terms: dict[tuple[int, int, int], Terminal] = {}
    for l_idx, gx, gy, term in sym_cells:
        for tx in range(nx):
            for ty in range(ny):
                ix = tx * cell_n + gx
                iy = ty * cell_n + gy
                grid_terms[(l_idx, ix, iy)] = term

    # Prune disconnected floating islands via 3D BFS from the left ('+') and right ('-') rails
    from collections import deque

    reachable: set[tuple[int, int, int]] = set()
    for target_t, edge_x in (("+", 0), ("-", total_gx - 1)):
        q: deque[tuple[int, int, int]] = deque()
        for l_idx in range(n_layers):
            for iy in range(total_gy):
                node = (l_idx, edge_x, iy)
                if grid_terms.get(node) == target_t and node not in reachable:
                    reachable.add(node)
                    q.append(node)
        while q:
            cl, cx, cy = q.popleft()
            neighbors = [
                (cl, cx + 1, cy),
                (cl, cx - 1, cy),
                (cl, cx, cy + 1),
                (cl, cx, cy - 1),
            ]
            if add_vias and n_layers > 1:
                neighbors.extend([(cl + 1, cx, cy), (cl - 1, cx, cy)])
            for nb in neighbors:
                if nb not in reachable and grid_terms.get(nb) == target_t:
                    reachable.add(nb)
                    q.append(nb)

    grid_terms = {k: v for k, v in grid_terms.items() if k in reachable}

    for (l_idx, ix, iy), term in grid_terms.items():
        x0 = ix * pitch
        y0 = iy * pitch
        layout.add_rect(l_idx, x0, y0, x0 + pad_w, y0 + pad_w, term)

    # Connect adjacent same-terminal cells with bridges so islands merge cleanly
    for (l_idx, ix, iy), term in list(grid_terms.items()):
        x0 = ix * pitch
        y0 = iy * pitch
        if grid_terms.get((l_idx, ix + 1, iy)) == term:
            nx0 = (ix + 1) * pitch
            layout.add_rect(l_idx, x0 + pad_w - 1e-5, y0, nx0 + 1e-5, y0 + pad_w, term)
        if grid_terms.get((l_idx, ix, iy + 1)) == term:
            ny0 = (iy + 1) * pitch
            layout.add_rect(l_idx, x0, y0 + pad_w - 1e-5, x0 + pad_w, ny0 + 1e-5, term)

    # Add perimeter busbars on left/right for '+' and '-' to guarantee single-component nets
    core_w = (total_gx - 1) * pitch + pad_w
    core_h = (total_gy - 1) * pitch + pad_w
    rail_gap = s_min
    left_x0 = -(pad_w + rail_gap)
    right_x0 = core_w + rail_gap

    for l_idx in range(n_layers):
        layout.add_rect(l_idx, left_x0, 0.0, left_x0 + pad_w, core_h, "+")
        layout.add_rect(l_idx, right_x0, 0.0, right_x0 + pad_w, core_h, "-")
        # Connect boundary '+' cells to left rail and '-' cells to right rail
        for iy in range(total_gy):
            y0 = iy * pitch
            if grid_terms.get((l_idx, 0, iy)) == "+":
                layout.add_rect(l_idx, left_x0 + pad_w, y0, 0.0, y0 + pad_w, "+")
            if grid_terms.get((l_idx, total_gx - 1, iy)) == "-":
                layout.add_rect(l_idx, core_w, y0, right_x0, y0 + pad_w, "-")

    if add_vias and n_layers > 1:
        for l_idx in range(n_layers - 1):
            v_rule = stackup.via_between(l_idx)
            if v_rule is None:
                continue
            for iy in range(0, total_gy, 2):
                cy = iy * pitch + 0.5 * pad_w
                layout.add_via(l_idx, left_x0 + 0.5 * pad_w, cy, v_rule.size_um, "+")
                layout.add_via(l_idx, right_x0 + 0.5 * pad_w, cy, v_rule.size_um, "-")
            # Core vias where adjacent layers share the same terminal
            for (kl, ix, iy), term in grid_terms.items():
                if kl == l_idx and grid_terms.get((l_idx + 1, ix, iy)) == term:
                    layout.add_via(
                        l_idx,
                        ix * pitch + 0.5 * pad_w,
                        iy * pitch + 0.5 * pad_w,
                        v_rule.size_um,
                        term,
                    )

    layout.ports = [
        Port(name="P_plus", terminal="+", layer_idx=0, x=left_x0 + 0.5 * pad_w, y=0.5 * core_h),
        Port(name="P_minus", terminal="-", layer_idx=0, x=right_x0 + 0.5 * pad_w, y=0.5 * core_h),
    ]
    return layout


def _compile_lsystem(spec: dict[str, Any], stackup: StackupConfig) -> CapacitorLayout:
    """Compile a Manhattan L-system turtle grammar into a dual-terminal MOM layout."""
    n_layers = min(int(spec.get("num_layers", stackup.num_layers)), stackup.num_layers)
    axiom = str(spec.get("axiom", "A"))
    rules: dict[str, str] = {str(k): str(v) for k, v in spec.get("rules", {}).items()}
    order = max(1, min(4, int(spec.get("order", 2))))
    z_mode = str(spec.get("z_mode", "alternating"))
    add_vias = bool(spec.get("add_vias", True))

    seq = axiom
    for _ in range(order):
        seq = "".join(rules.get(ch, ch) for ch in seq)

    w_min = max(l.min_width_um for l in stackup.layers[:n_layers])
    s_min = max(l.min_spacing_um for l in stackup.layers[:n_layers])
    pitch = w_min + s_min
    step = 2.0 * pitch

    # Trace Manhattan turtle path on integer grid
    gx, gy = 0, 0
    dx, dy = 1, 0
    g_pts: list[tuple[int, int]] = [(gx, gy)]
    for ch in seq:
        if ch == "F":
            gx += dx
            gy += dy
            g_pts.append((gx, gy))
        elif ch == "+":
            dx, dy = -dy, dx
        elif ch == "-":
            dx, dy = dy, -dx

    if len(g_pts) < 2:
        g_pts.append((1, 0))

    layout = CapacitorLayout(
        name=str(spec.get("name", f"decl_lsystem_{n_layers}L_ord{order}")),
        num_layers=n_layers,
        metadata={"topology": str(spec.get("name", "decl_lsystem")), "ir_mode": "lsystem"},
    )

    if n_layers >= 2 and z_mode == "alternating":
        # Opposite-polarity alternating layers: zero same-layer shorts, high C_area + C_fringe
        for l_idx in range(n_layers):
            term: Terminal = "-" if (l_idx % 2 == 1) else "+"
            shift = 0.5 * pitch if (l_idx % 2 == 1) else 0.0
            for i in range(len(g_pts) - 1):
                x0, y0 = g_pts[i][0] * step + shift, g_pts[i][1] * step + shift
                x1, y1 = g_pts[i + 1][0] * step + shift, g_pts[i + 1][1] * step + shift
                rx0, ry0 = min(x0, x1) - 0.5 * w_min, min(y0, y1) - 0.5 * w_min
                rx1, ry1 = max(x0, x1) + 0.5 * w_min, max(y0, y1) + 0.5 * w_min
                layout.add_rect(l_idx, rx0, ry0, rx1, ry1, term)
        if add_vias and n_layers >= 3:
            v0_rule = stackup.via_between(0)
            # Connect M1 and M3 '+' at start point if pad fits, or via-strap at start
            p0x, p0y = g_pts[0][0] * step, g_pts[0][1] * step
            if v0_rule is not None:
                pad_w = max(w_min, v0_rule.size_um + 2.0 * v0_rule.min_enclosure_um)
                # M1->M2->M3 strapping is skipped if M2 is '-', so keep 2L/3L ports on M1 & M2
                _ = pad_w
        p0_x, p0_y = g_pts[0][0] * step, g_pts[0][1] * step
        p1_x, p1_y = g_pts[0][0] * step + 0.5 * pitch, g_pts[0][1] * step + 0.5 * pitch
        layout.ports = [
            Port(name="P_plus", terminal="+", layer_idx=0, x=p0_x, y=p0_y),
            Port(name="P_minus", terminal="-", layer_idx=1, x=p1_x, y=p1_y),
        ]
    else:
        # Coplanar 1L / aligned fallback: primary trace '+' and non-colliding outer '-' rail
        for l_idx in range(n_layers):
            for i in range(len(g_pts) - 1):
                x0, y0 = g_pts[i][0] * step, g_pts[i][1] * step
                x1, y1 = g_pts[i + 1][0] * step, g_pts[i + 1][1] * step
                rx0, ry0 = min(x0, x1) - 0.5 * w_min, min(y0, y1) - 0.5 * w_min
                rx1, ry1 = max(x0, x1) + 0.5 * w_min, max(y0, y1) + 0.5 * w_min
                layout.add_rect(l_idx, rx0, ry0, rx1, ry1, "+")
        bx0, by0, bx1, by1 = layout.bbox
        rail_x0 = bx1 + s_min
        for l_idx in range(n_layers):
            layout.add_rect(l_idx, rail_x0, by0, rail_x0 + w_min, by1, "-")
        layout.ports = [
            Port(name="P_plus", terminal="+", layer_idx=0, x=g_pts[0][0] * step, y=g_pts[0][1] * step),
            Port(name="P_minus", terminal="-", layer_idx=0, x=rail_x0 + 0.5 * w_min, y=0.5 * (by0 + by1)),
        ]
    return layout


def _compile_routing_graph(spec: dict[str, Any], stackup: StackupConfig) -> CapacitorLayout:
    """Compile explicit Manhattan paths, vias, and ports into a CapacitorLayout."""
    n_layers = min(int(spec.get("num_layers", stackup.num_layers)), stackup.num_layers)
    grid = float(spec.get("grid_um", 0.005))
    layout = CapacitorLayout(
        name=str(spec.get("name", f"decl_graph_{n_layers}L")),
        num_layers=n_layers,
        metadata={"topology": str(spec.get("name", "decl_graph")), "ir_mode": "routing_graph"},
    )

    for path in spec.get("paths", []):
        l_idx = int(path["layer"])
        if not (0 <= l_idx < n_layers):
            continue
        term: Terminal = path["terminal"]
        w = float(path.get("width_um", stackup.layers[l_idx].min_width_um))
        pts = [(float(p[0]), float(p[1])) for p in path["points"]]
        for i in range(len(pts) - 1):
            x0, y0 = _snap(pts[i][0], grid), _snap(pts[i][1], grid)
            x1, y1 = _snap(pts[i + 1][0], grid), _snap(pts[i + 1][1], grid)
            rx0, ry0 = min(x0, x1) - 0.5 * w, min(y0, y1) - 0.5 * w
            rx1, ry1 = max(x0, x1) + 0.5 * w, max(y0, y1) + 0.5 * w
            layout.add_rect(l_idx, rx0, ry0, rx1, ry1, term)

    for via in spec.get("vias", []):
        l_idx = int(via["lower_layer"])
        v_rule = stackup.via_between(l_idx)
        size = float(via.get("size_um", v_rule.size_um if v_rule else 0.065))
        layout.add_via(l_idx, float(via["x"]), float(via["y"]), size, via["terminal"])

    for port in spec.get("ports", []):
        layout.ports.append(
            Port(
                name=str(port.get("name", f"P_{port['terminal']}")),
                terminal=port["terminal"],
                layer_idx=int(port.get("layer", 0)),
                x=float(port["x"]),
                y=float(port["y"]),
            )
        )
    return layout


def _compile_mortise_tenon(spec: dict[str, Any], stackup: StackupConfig) -> CapacitorLayout:
    """Compile a native-pitch 3D mortise-tenon array (Chen et al., DATE 2017).

    Combines shared '-' mortise walls (multiple-tenon wall merging) with
    recessed '+' tenon spines and per-layer native pitch fingers inside each
    mortise cavity, isolating via pads to the shared walls and spines.
    """
    n_layers = min(int(spec.get("num_layers", stackup.num_layers)), stackup.num_layers)
    nx = max(1, int(spec.get("nx", 2)))
    ny = max(1, int(spec.get("ny", 2)))
    cell_w = float(spec.get("cell_width_um", 5.0))
    cell_h = float(spec.get("cell_height_um", 5.0))
    wall_w = float(spec.get("wall_width_um", 0.16))
    spine_w = float(spec.get("spine_width_um", 0.16))
    recess_um = float(spec.get("recess_um", 0.04))
    add_vias = bool(spec.get("add_vias", True))

    s_max = max(l.min_spacing_um for l in stackup.layers[:n_layers])
    grid = 0.005
    total_w = _snap(nx * cell_w + (nx + 1) * wall_w, grid)
    total_h = _snap(ny * cell_h + (ny + 1) * wall_w, grid)

    layout = CapacitorLayout(
        name=str(spec.get("name", f"decl_mortise_tenon_{n_layers}L")),
        num_layers=n_layers,
        metadata={"topology": str(spec.get("name", "mortise_tenon")), "ir_mode": "mortise_tenon"},
    )

    top_bar_y0 = _snap(total_h + s_max + 0.01, grid)
    top_bar_y1 = _snap(top_bar_y0 + wall_w, grid)
    bot_bar_y1 = 0.0
    bot_bar_y0 = _snap(-wall_w, grid)

    for l_idx in range(n_layers):
        layer = stackup.layers[l_idx]
        w = layer.min_width_um
        s = layer.min_spacing_um
        pitch = _snap(w + s, grid)

        layout.add_rect(l_idx, 0.0, bot_bar_y0, total_w, bot_bar_y1, "-")
        for col in range(nx + 1):
            wx0 = _snap(col * (cell_w + wall_w), grid)
            wx1 = _snap(wx0 + wall_w, grid)
            layout.add_rect(l_idx, wx0, 0.0, wx1, total_h, "-")

        layout.add_rect(l_idx, 0.0, top_bar_y0, total_w, top_bar_y1, "+")

        for col in range(nx):
            cav_x0 = _snap(col * (cell_w + wall_w) + wall_w, grid)
            cav_x1 = _snap(cav_x0 + cell_w, grid)
            cx = _snap(0.5 * (cav_x0 + cav_x1), grid)
            sx0 = _snap(cx - 0.5 * spine_w, grid)
            sx1 = _snap(cx + 0.5 * spine_w, grid)
            spine_y0 = _snap(s_max + recess_um, grid)
            layout.add_rect(l_idx, sx0, spine_y0, sx1, top_bar_y0 + 1e-5, "+")

            y_start = _snap(s_max + recess_um + 0.005, grid)
            idx = 0
            while True:
                fy0 = _snap(y_start + idx * pitch, grid)
                fy1 = _snap(fy0 + w, grid)
                if fy1 > total_h - s_max - 0.01:
                    break
                term: Terminal = "+" if ((idx + l_idx) % 2 == 0) else "-"
                if term == "+":
                    lx0 = _snap(cav_x0 + s + 0.005, grid)
                    rx1 = _snap(cav_x1 - s - 0.005, grid)
                    if lx0 < sx0:
                        layout.add_rect(l_idx, lx0, fy0, sx0 + 1e-5, fy1, "+")
                    if sx1 < rx1:
                        layout.add_rect(l_idx, sx1 - 1e-5, fy0, rx1, fy1, "+")
                else:
                    lx1 = _snap(sx0 - s - 0.005, grid)
                    rx0 = _snap(sx1 + s + 0.005, grid)
                    if cav_x0 < lx1:
                        layout.add_rect(l_idx, cav_x0 - 1e-5, fy0, lx1, fy1, "-")
                    if rx0 < cav_x1:
                        layout.add_rect(l_idx, rx0, fy0, cav_x1 + 1e-5, fy1, "-")
                idx += 1

    if add_vias and n_layers > 1:
        for l_idx in range(n_layers - 1):
            v_rule = stackup.via_between(l_idx)
            if v_rule is None:
                continue
            step = _snap(v_rule.size_um + v_rule.min_spacing_um + 0.02, grid)
            vy = _snap(0.15, grid)
            while vy <= total_h - 0.15:
                for col in range(nx + 1):
                    wx = _snap(col * (cell_w + wall_w) + 0.5 * wall_w, grid)
                    layout.add_via(l_idx, wx, vy, v_rule.size_um, "-")
                for col in range(nx):
                    cav_x0 = _snap(col * (cell_w + wall_w) + wall_w, grid)
                    cx = _snap(cav_x0 + 0.5 * cell_w, grid)
                    if vy >= s_max + recess_um + 0.1:
                        layout.add_via(l_idx, cx, vy, v_rule.size_um, "+")
                vy = _snap(vy + step, grid)
            vx = _snap(0.15, grid)
            while vx <= total_w - 0.15:
                layout.add_via(l_idx, vx, _snap(0.5 * (top_bar_y0 + top_bar_y1), grid), v_rule.size_um, "+")
                layout.add_via(l_idx, vx, _snap(0.5 * (bot_bar_y0 + bot_bar_y1), grid), v_rule.size_um, "-")
                vx = _snap(vx + step, grid)

    layout.ports = [
        Port(name="P_plus", terminal="+", layer_idx=0, x=0.5 * total_w, y=0.5 * (top_bar_y0 + top_bar_y1)),
        Port(name="P_minus", terminal="-", layer_idx=0, x=0.5 * total_w, y=0.5 * (bot_bar_y0 + bot_bar_y1)),
    ]
    return layout


def _compile_tiled_spiral(spec: dict[str, Any], stackup: StackupConfig) -> CapacitorLayout:
    """Compile a parallel-tiled native-pitch C4 quad-spiral array (Huang et al., ISCAS 2021).

    Tiles (gx x gy) compact 4-arm native-pitch spirals with shared '-' guard
    rings on M1-M2 and an M3 '+' bridge busbar connecting all '+' center hubs,
    lowering series resistance R_s while preserving native-pitch density.
    """
    n_layers = min(int(spec.get("num_layers", stackup.num_layers)), stackup.num_layers)
    gx = max(1, int(spec.get("gx", 2)))
    gy = max(1, int(spec.get("gy", 2)))
    cell_um = float(spec.get("cell_size_um", 5.0))
    ring_w = float(spec.get("ring_width_um", 0.14))
    add_vias = bool(spec.get("add_vias", True))
    grid = 0.005

    layout = CapacitorLayout(
        name=str(spec.get("name", f"decl_tiled_spiral_{gx}x{gy}_{n_layers}L")),
        num_layers=n_layers,
        metadata={"topology": str(spec.get("name", "tiled_spiral")), "ir_mode": "tiled_spiral"},
    )

    half = _snap(0.5 * cell_um, grid)
    step_c = _snap(cell_um + ring_w, grid)
    r_max = _snap(half - 0.18, grid)
    r_min = 0.45

    def _add_seg(l_idx: int, x0: float, y0: float, x1: float, y1: float, w: float, term: Terminal) -> None:
        # Use deterministic floor-half-up snapping so opposite signs never shift gap by 0.005 um
        def _det_snap(val: float) -> float:
            return round(math.floor(val / grid + 0.5 + 1e-9) * grid, 4)

        if abs(x1 - x0) >= abs(y1 - y0):
            rx0 = _det_snap(min(x0, x1) - 0.5 * w)
            rx1 = _det_snap(max(x0, x1) + 0.5 * w)
            ry0 = _det_snap(y0 - 0.5 * w)
            ry1 = round(ry0 + w, 4)
        else:
            rx0 = _det_snap(x0 - 0.5 * w)
            rx1 = round(rx0 + w, 4)
            ry0 = _det_snap(min(y0, y1) - 0.5 * w)
            ry1 = _det_snap(max(y0, y1) + 0.5 * w)
        layout.add_rect(l_idx, rx0, ry0, rx1, ry1, term)

    def _rot90(pts: list[tuple[float, float]], times: int) -> list[tuple[float, float]]:
        out = list(pts)
        for _ in range(times):
            out = [(py, -px) for (px, py) in out]
        return out

    max_x = _snap(gx * step_c, grid)
    max_y = _snap(gy * step_c, grid)
    ring_layers = [0, 1] if (n_layers >= 3 and (gx > 1 or gy > 1)) else list(range(n_layers))
    for l_idx in ring_layers:
        for ix in range(gx + 1):
            rx = _snap(ix * step_c, grid)
            _add_seg(l_idx, rx, 0.0, rx, max_y, ring_w, "-")
        for iy in range(gy + 1):
            ry = _snap(iy * step_c, grid)
            _add_seg(l_idx, 0.0, ry, max_x, ry, ring_w, "-")

    if n_layers >= 3 and (gx > 1 or gy > 1):
        _add_seg(2, 0.0, 0.0, 0.0, max_y, ring_w, "-")
        _add_seg(2, max_x, 0.0, max_x, max_y, ring_w, "-")
        _add_seg(2, 0.0, 0.0, max_x, 0.0, ring_w, "-")
        top_plus_y = _snap(max_y + ring_w + 0.10, grid)
        _add_seg(2, step_c * 0.5, top_plus_y, max_x - step_c * 0.5, top_plus_y, ring_w, "+")

    for ix in range(gx):
        for iy in range(gy):
            cx = _snap((ix + 0.5) * step_c, grid)
            cy = _snap((iy + 0.5) * step_c, grid)
            if n_layers >= 3 and (gx > 1 or gy > 1):
                top_plus_y = _snap(max_y + ring_w + 0.10, grid)
                _add_seg(2, cx, cy, cx, top_plus_y, ring_w, "+")

            for l_idx in range(n_layers):
                if n_layers >= 3 and (gx > 1 or gy > 1) and l_idx == 2:
                    continue
                layer = stackup.layers[l_idx]
                w = layer.min_width_um
                s = layer.min_spacing_um
                p = _snap(w + s, grid)
                term_a: Terminal = "+" if (l_idx % 2 == 0) else "-"
                term_b: Terminal = "-" if (l_idx % 2 == 0) else "+"

                arm0: list[tuple[float, float]] = [(-r_max, r_max)]
                cur_x, cur_y = -r_max, r_max
                k = 0
                while True:
                    inset_next = (k + 1) * p
                    if r_max - inset_next < r_min:
                        break
                    side = k % 4
                    val = _snap(r_max - inset_next, grid)
                    if side == 0:
                        cur_x = val
                    elif side == 1:
                        cur_y = -val
                    elif side == 2:
                        cur_x = -val
                    else:
                        cur_y = val
                    arm0.append((_snap(cur_x, grid), _snap(cur_y, grid)))
                    k += 1

                for arm in range(4):
                    term = term_a if (arm % 2 == 0) else term_b
                    rpts = _rot90(arm0, arm)
                    for m in range(len(rpts) - 1):
                        _add_seg(l_idx, cx + rpts[m][0], cy + rpts[m][1], cx + rpts[m + 1][0], cy + rpts[m + 1][1], w, term)

                ex, ey = arm0[-1]
                if l_idx % 2 == 0:
                    for seg in ([(ex, ey), (0.0, ey)], [(0.0, ey), (0.0, -ey)], [(0.0, -ey), (-ex, -ey)]):
                        _add_seg(l_idx, cx + seg[0][0], cy + seg[0][1], cx + seg[1][0], cy + seg[1][1], w, "+")
                else:
                    for seg in ([(ey, -ex), (ey, 0.0)], [(ey, 0.0), (-ey, 0.0)], [(-ey, 0.0), (-ey, ex)]):
                        _add_seg(l_idx, cx + seg[0][0], cy + seg[0][1], cx + seg[1][0], cy + seg[1][1], w, "+")
                _add_seg(l_idx, cx - 0.06, cy, cx + 0.06, cy, 0.14, "+")

                if l_idx in ring_layers:
                    if l_idx % 2 == 0:
                        _add_seg(l_idx, cx + r_max, cy + r_max, cx + half, cy + r_max, w, "-")
                        _add_seg(l_idx, cx + half, cy + r_max, cx + half, cy + half, w, "-")
                        _add_seg(l_idx, cx - r_max, cy - r_max, cx - half, cy - r_max, w, "-")
                        _add_seg(l_idx, cx - half, cy - r_max, cx - half, cy - half, w, "-")
                    else:
                        _add_seg(l_idx, cx - r_max, cy + r_max, cx - half, cy + r_max, w, "-")
                        _add_seg(l_idx, cx - half, cy + r_max, cx - half, cy + half, w, "-")
                        _add_seg(l_idx, cx + r_max, cy - r_max, cx + half, cy - r_max, w, "-")
                        _add_seg(l_idx, cx + half, cy - r_max, cx + half, cy - half, w, "-")

            if add_vias and n_layers >= 2:
                for vl in range(n_layers - 1):
                    vr = stackup.via_between(vl)
                    if vr is not None:
                        layout.add_via(vl, cx, cy, vr.size_um, "+")

    if add_vias and n_layers >= 2:
        vr0 = stackup.via_between(0)
        if vr0 is not None:
            step_v = _snap(vr0.size_um + vr0.min_spacing_um + 0.03, grid)
            for ix in range(gx + 1):
                rx = _snap(ix * step_c, grid)
                vy = 0.2
                while vy <= max_y - 0.2:
                    layout.add_via(0, rx, _snap(vy, grid), vr0.size_um, "-")
                    vy += step_v

    port_plus_y = _snap(max_y + ring_w + 0.10, grid) if (n_layers >= 3 and (gx > 1 or gy > 1)) else _snap(0.5 * step_c, grid)
    port_plus_l = 2 if (n_layers >= 3 and (gx > 1 or gy > 1)) else 0
    layout.ports = [
        Port(name="P_plus", terminal="+", layer_idx=port_plus_l, x=_snap(0.5 * step_c, grid), y=port_plus_y),
        Port(name="P_minus", terminal="-", layer_idx=0, x=0.0, y=_snap(0.5 * max_y, grid)),
    ]
    return layout


def _compile_chord_fractal(spec: dict[str, Any], stackup: StackupConfig) -> CapacitorLayout:
    """Compile a fixed-boundary inner-chord fractal capacitor (Chien & Hsu, TED 2016).

    Confines geometric growth strictly inside a fixed L x L rectangle using
    per-layer native pitch and multi-layer via-strapped perimeter spines to
    eliminate the high series resistance of single-layer minimum-width traces.
    """
    n_layers = min(int(spec.get("num_layers", stackup.num_layers)), stackup.num_layers)
    size_um = float(spec.get("size_um", 10.0))
    rail_w = float(spec.get("rail_width_um", 0.20))
    add_vias = bool(spec.get("add_vias", True))
    grid = 0.005

    layout = CapacitorLayout(
        name=str(spec.get("name", f"decl_chord_fractal_{n_layers}L")),
        num_layers=n_layers,
        metadata={"topology": str(spec.get("name", "chord_fractal")), "ir_mode": "chord_fractal"},
    )

    s_max = max(l.min_spacing_um for l in stackup.layers[:n_layers])
    core_w = _snap(size_um - 2.0 * rail_w - 2.0 * s_max, grid)
    core_h = _snap(size_um - 2.0 * rail_w - 2.0 * s_max, grid)
    left_x0 = _snap(-rail_w - s_max, grid)
    right_x0 = _snap(core_w + s_max, grid)
    bot_y0 = _snap(-rail_w - s_max, grid)
    top_y0 = _snap(core_h + s_max, grid)

    for l_idx in range(n_layers):
        layer = stackup.layers[l_idx]
        w = layer.min_width_um
        s = layer.min_spacing_um
        p = _snap(w + s, grid)

        layout.add_rect(l_idx, left_x0, 0.0, left_x0 + rail_w, top_y0 + rail_w, "+")
        layout.add_rect(l_idx, left_x0, top_y0, core_w - s_max, top_y0 + rail_w, "+")
        layout.add_rect(l_idx, right_x0, bot_y0, right_x0 + rail_w, core_h, "-")
        layout.add_rect(l_idx, s_max, bot_y0, right_x0 + rail_w, bot_y0 + rail_w, "-")

        n_steps = int(min(core_w, core_h) // p)
        for k in range(n_steps):
            offset = _snap(k * p, grid)
            term: Terminal = "+" if ((k + l_idx) % 2 == 0) else "-"
            # Interleaved L-chords: both '+' and '-' step inward by k*p from top-left / bottom-right
            # Horizontal leg from left ('+') or right ('-') + vertical leg from top ('+') or bottom ('-')
            if term == "+":
                hy1 = _snap(core_h - offset, grid)
                hy0 = round(hy1 - w, 4)
                hx1 = _snap(core_w - offset - s - 0.005, grid)
                vx0 = _snap(offset, grid)
                vx1 = round(vx0 + w, 4)
                vy0 = _snap(offset + s + 0.005, grid)
                if hx1 > left_x0 + rail_w + w:
                    layout.add_rect(l_idx, left_x0 + rail_w, hy0, hx1, hy1, "+")
                if top_y0 > vy0 + w:
                    layout.add_rect(l_idx, vx0, vy0, vx1, top_y0, "+")
            else:
                hy0 = _snap(offset, grid)
                hy1 = round(hy0 + w, 4)
                hx0 = _snap(offset + s + 0.005, grid)
                vx1 = _snap(core_w - offset, grid)
                vx0 = round(vx1 - w, 4)
                vy1 = _snap(core_h - offset - s - 0.005, grid)
                if right_x0 > hx0 + w:
                    layout.add_rect(l_idx, hx0, hy0, right_x0, hy1, "-")
                if vy1 > bot_y0 + rail_w + w:
                    layout.add_rect(l_idx, vx0, bot_y0 + rail_w, vx1, vy1, "-")

    if add_vias and n_layers > 1:
        for l_idx in range(n_layers - 1):
            vr = stackup.via_between(l_idx)
            if vr is None:
                continue
            step_v = _snap(vr.size_um + vr.min_spacing_um + 0.02, grid)
            pos = 0.2
            while pos <= core_h - 0.2:
                layout.add_via(l_idx, _snap(left_x0 + 0.5 * rail_w, grid), _snap(pos, grid), vr.size_um, "+")
                layout.add_via(l_idx, _snap(right_x0 + 0.5 * rail_w, grid), _snap(pos, grid), vr.size_um, "-")
                pos += step_v

    layout.ports = [
        Port(name="P_plus", terminal="+", layer_idx=0, x=_snap(left_x0 + 0.5 * rail_w, grid), y=_snap(0.5 * core_h, grid)),
        Port(name="P_minus", terminal="-", layer_idx=0, x=_snap(right_x0 + 0.5 * rail_w, grid), y=_snap(0.5 * core_h, grid)),
    ]
    return layout


def _add_l_rails_and_vias(
    layout: CapacitorLayout,
    stackup: StackupConfig,
    n_layers: int,
    size_um: float,
    rail_w: float,
    add_vias: bool = True,
    grid: float = 0.005,
) -> tuple[float, float, float, float, float, float, float, float, float]:
    """Add via-strapped '+' (left/top) and '-' (right/bottom) L-rails and return core bounds."""
    s_max = max(l.min_spacing_um for l in stackup.layers[:n_layers])
    if add_vias and n_layers > 1 and stackup.vias:
        min_pad = max(v.size_um + 2.0 * v.min_enclosure_um for v in stackup.vias[: n_layers - 1])
        rail_w = max(rail_w, min_pad)
    rail_w = _snap(rail_w, grid)

    core_w = _snap(size_um - 2.0 * rail_w - 2.0 * s_max, grid)
    core_h = _snap(size_um - 2.0 * rail_w - 2.0 * s_max, grid)
    left_x0 = _snap(-rail_w - s_max, grid)
    right_x0 = _snap(core_w + s_max, grid)
    bot_y0 = _snap(-rail_w - s_max, grid)
    top_y0 = _snap(core_h + s_max, grid)

    for l_idx in range(n_layers):
        layout.add_rect(l_idx, left_x0, 0.0, left_x0 + rail_w, top_y0 + rail_w, "+")
        layout.add_rect(l_idx, left_x0, top_y0, core_w - s_max, top_y0 + rail_w, "+")
        layout.add_rect(l_idx, right_x0, bot_y0, right_x0 + rail_w, core_h, "-")
        layout.add_rect(l_idx, s_max, bot_y0, right_x0 + rail_w, bot_y0 + rail_w, "-")

    if add_vias and n_layers > 1:
        for l_idx in range(n_layers - 1):
            vr = stackup.via_between(l_idx)
            if vr is None:
                continue
            step_v = _snap(vr.size_um + vr.min_spacing_um + 0.02, grid)
            pos = 0.2
            while pos <= core_h - 0.2:
                layout.add_via(l_idx, _snap(left_x0 + 0.5 * rail_w, grid), _snap(pos, grid), vr.size_um, "+")
                layout.add_via(l_idx, _snap(right_x0 + 0.5 * rail_w, grid), _snap(pos, grid), vr.size_um, "-")
                pos += step_v

    layout.ports = [
        Port(name="P_plus", terminal="+", layer_idx=0, x=_snap(left_x0 + 0.5 * rail_w, grid), y=_snap(0.5 * core_h, grid)),
        Port(name="P_minus", terminal="-", layer_idx=0, x=_snap(right_x0 + 0.5 * rail_w, grid), y=_snap(0.5 * core_h, grid)),
    ]
    return core_w, core_h, left_x0, right_x0, bot_y0, top_y0, rail_w, s_max, grid


def _fill_leaf_region(
    layout: CapacitorLayout,
    stackup: StackupConfig,
    n_layers: int,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    s_max: float,
    pattern: str,
    bot_net: Terminal = "-",
    top_net: Terminal = "+",
    core_h_ref: float = 1e9,
    grid: float = 0.005,
) -> None:
    """Fill a partitioned leaf [x0, y0, x1, y1] with '+' on left, '-' on right."""
    w_box = x1 - x0
    h_box = y1 - y0
    if w_box < 0.25 or h_box < 0.25:
        return

    can_vert = (bot_net == "-" and top_net == "+")
    if not can_vert and pattern in ("comb_v", "chord", "cross_weave"):
        pattern = "comb_h"

    for l_idx in range(n_layers):
        layer = stackup.layers[l_idx]
        w = layer.min_width_um
        s = layer.min_spacing_um
        p = _snap(w + s, grid)

        eff_pat = pattern
        if pattern == "cross_weave":
            eff_pat = "comb_h" if (l_idx % 2 == 0) else "comb_v"

        if eff_pat == "comb_h":
            n_f = int((h_box + s) // p)
            for k in range(n_f):
                fy0 = _snap(y0 + k * p, grid)
                fy1 = round(fy0 + w, 4)
                if fy1 > y1:
                    break
                if (k + l_idx) % 2 == 0:
                    fx1 = _snap(x1 - s, grid)
                    if fx1 > x0 + w:
                        layout.add_rect(l_idx, _snap(x0 - s_max, grid), fy0, fx1, fy1, "+")
                else:
                    fx0 = _snap(x0 + s, grid)
                    if x1 + s_max > fx0 + w:
                        layout.add_rect(l_idx, fx0, fy0, _snap(x1 + s_max, grid), fy1, "-")

        elif eff_pat == "comb_v":
            n_f = int((w_box + s) // p)
            for k in range(n_f):
                fx0 = _snap(x0 + k * p, grid)
                fx1 = round(fx0 + w, 4)
                if fx1 > x1:
                    break
                if (k + l_idx) % 2 == 0:
                    if y1 >= core_h_ref - 1e-6 and fx1 > core_h_ref - s_max:
                        continue
                    fy0 = _snap(y0 + s, grid)
                    if y1 + s_max > fy0 + w:
                        layout.add_rect(l_idx, fx0, fy0, fx1, _snap(y1 + s_max, grid), "+")
                else:
                    if y0 <= 1e-6 and fx0 < s_max:
                        continue
                    fy1 = _snap(y1 - s, grid)
                    if fy1 > y0 + w:
                        layout.add_rect(l_idx, fx0, _snap(y0 - s_max, grid), fx1, fy1, "-")

        else:
            # Concentric L-chord steps inside the leaf box (stop before midpoint to avoid +/- crossing)
            n_steps = max(1, int((0.5 * min(w_box, h_box) - s_max) // p))
            for k in range(n_steps):
                off = _snap(k * p, grid)
                if (k + l_idx) % 2 == 0:
                    hy1 = _snap(y1 - off, grid)
                    hy0 = round(hy1 - w, 4)
                    hx1 = _snap(x1 - off - s - 0.005, grid)
                    vx0 = _snap(x0 + off, grid)
                    vx1 = round(vx0 + w, 4)
                    vy0 = _snap(y0 + off + s + 0.005, grid)
                    if hx1 > x0 + w and hy0 >= y0 + 0.5 * h_box:
                        layout.add_rect(l_idx, _snap(x0 - s_max, grid), hy0, hx1, hy1, "+")
                    if y1 > vy0 + w and vx1 <= x0 + 0.5 * w_box - s and not (y1 >= core_h_ref - 1e-6 and vx1 > core_h_ref - s_max):
                        layout.add_rect(l_idx, vx0, vy0, vx1, _snap(y1 + s_max, grid), "+")
                else:
                    hy0 = _snap(y0 + off, grid)
                    hy1 = round(hy0 + w, 4)
                    hx0 = _snap(x0 + off + s + 0.005, grid)
                    vx1 = _snap(x1 - off, grid)
                    vx0 = round(vx1 - w, 4)
                    vy1 = _snap(y1 - off - s - 0.005, grid)
                    if x1 > hx0 + w and hy1 <= y0 + 0.5 * h_box - s:
                        layout.add_rect(l_idx, hx0, hy0, _snap(x1 + s_max, grid), hy1, "-")
                    if vy1 > y0 + w and vx0 >= x0 + 0.5 * w_box and not (y0 <= 1e-6 and vx0 < s_max):
                        layout.add_rect(l_idx, vx0, _snap(y0 - s_max, grid), vx1, vy1, "-")


def _compile_recursive_partition(spec: dict[str, Any], stackup: StackupConfig) -> CapacitorLayout:
    """Compile a hierarchical BSP/quadtree capacitor with tapered spines and heterogeneous leaves."""
    n_layers = min(int(spec.get("num_layers", stackup.num_layers)), stackup.num_layers)
    size_um = float(spec.get("size_um", 20.0))
    rail_w = float(spec.get("rail_width_um", 0.24))
    max_depth = max(1, min(5, int(spec.get("max_depth", 3))))
    split_rule = str(spec.get("split_rule", "golden"))
    leaf_modes: list[str] = list(spec.get("leaf_modes", ["comb_h", "comb_v", "chord", "cross_weave"]))
    add_vias = bool(spec.get("add_vias", True))
    seed = int(spec.get("seed", 42))
    rng = random.Random(seed)
    grid = 0.005

    layout = CapacitorLayout(
        name=str(spec.get("name", f"decl_recursive_partition_{n_layers}L")),
        num_layers=n_layers,
        metadata={"topology": str(spec.get("name", "recursive_partition")), "ir_mode": "recursive_partition"},
    )
    core_w, core_h, _, _, _, _, rail_w_eff, s_max, _ = _add_l_rails_and_vias(
        layout, stackup, n_layers, size_um, rail_w, add_vias=add_vias, grid=grid
    )
    w_max = max(l.min_width_um for l in stackup.layers[:n_layers])
    leaf_counter = 0

    def _recurse(
        x0: float, y0: float, x1: float, y1: float,
        depth: int, orient: int, bot_net: Terminal, top_net: Terminal,
    ) -> None:
        nonlocal leaf_counter
        bw = x1 - x0
        bh = y1 - y0
        if depth >= max_depth or bw < 1.2 or bh < 1.2:
            pat = leaf_modes[leaf_counter % len(leaf_modes)]
            leaf_counter += 1
            _fill_leaf_region(
                layout, stackup, n_layers, x0, y0, x1, y1, s_max, pat,
                bot_net=bot_net, top_net=top_net, core_h_ref=core_h, grid=grid,
            )
            return

        spine_w = max(w_max, _snap(rail_w_eff * (0.65 ** (depth + 1)), grid))
        if split_rule == "golden":
            ratio = 0.382 if (depth % 2 == 0) else 0.618
        elif split_rule == "random":
            ratio = rng.uniform(0.35, 0.65)
        else:
            ratio = 0.5

        can_vert = (bot_net == "-" and top_net == "+") and (bw >= 2.0 * spine_w + 4.0 * s_max + 0.8)
        do_vert = can_vert and ((orient % 2 == 0) or (bh < 2.0 * spine_w + 4.0 * s_max + 0.8))
        if do_vert:
            xm = _snap(x0 + ratio * bw, grid)
            mx1 = _snap(xm - 0.5 * s_max, grid)
            mx0 = _snap(mx1 - spine_w, grid)
            px0 = _snap(xm + 0.5 * s_max, grid)
            px1 = _snap(px0 + spine_w, grid)
            for l_idx in range(n_layers):
                layout.add_rect(l_idx, mx0, _snap(y0 - s_max, grid), mx1, y1, "-")
                layout.add_rect(l_idx, px0, y0, px1, _snap(y1 + s_max, grid), "+")
            _recurse(x0, y0, _snap(mx0 - s_max, grid), y1, depth + 1, orient + 1, bot_net, top_net)
            _recurse(_snap(px1 + s_max, grid), y0, x1, y1, depth + 1, orient + 1, bot_net, top_net)
        elif bh >= 2.0 * spine_w + 4.0 * s_max + 0.8:
            ym = _snap(y0 + ratio * bh, grid)
            my1 = _snap(ym - 0.5 * s_max, grid)
            my0 = _snap(my1 - spine_w, grid)
            py0 = _snap(ym + 0.5 * s_max, grid)
            py1 = _snap(py0 + spine_w, grid)
            for l_idx in range(n_layers):
                layout.add_rect(l_idx, x0, my0, _snap(x1 + s_max, grid), my1, "-")
                layout.add_rect(l_idx, _snap(x0 - s_max, grid), py0, x1, py1, "+")
            _recurse(x0, y0, x1, _snap(my0 - s_max, grid), depth + 1, orient + 1, bot_net, "-")
            _recurse(x0, _snap(py1 + s_max, grid), x1, y1, depth + 1, orient + 1, "+", top_net)
        else:
            pat = leaf_modes[leaf_counter % len(leaf_modes)]
            leaf_counter += 1
            _fill_leaf_region(
                layout, stackup, n_layers, x0, y0, x1, y1, s_max, pat,
                bot_net=bot_net, top_net=top_net, core_h_ref=core_h, grid=grid,
            )

    _recurse(0.0, 0.0, core_w, core_h, 0, 0, "-", "+")
    return layout


def _emit_primal_dual_trees(
    layout: CapacitorLayout,
    l_idx: int,
    w: float,
    s: float,
    core_w: float,
    core_h: float,
    s_max: float,
    primal_edges: set[tuple[tuple[int, int], tuple[int, int]]],
    nx: int,
    ny: int,
    origin: float,
    invert: bool = False,
    grid: float = 0.005,
) -> None:
    """Emit a primal tree and its guaranteed-connected planar dual counter-electrode."""
    p = _snap(w + s, grid)
    p_term: Terminal = "-" if invert else "+"
    d_term: Terminal = "+" if invert else "-"

    def px(i: int) -> float:
        return _snap(origin + (2 * i + 1) * p, grid)

    def py(j: int) -> float:
        return _snap(origin + (2 * j + 1) * p, grid)

    def dx(i: int) -> float:
        return _snap(origin + 2 * i * p, grid)

    def dy(j: int) -> float:
        return _snap(origin + 2 * j * p, grid)

    # Emit primal tree edges
    for (i0, j0), (i1, j1) in primal_edges:
        x0, y0 = px(i0), py(j0)
        x1, y1 = px(i1), py(j1)
        layout.add_rect(l_idx, min(x0, x1) - 0.5 * w, min(y0, y1) - 0.5 * w, max(x0, x1) + 0.5 * w, max(y0, y1) + 0.5 * w, p_term)

    if not invert:
        rx, ry = px(0), py(ny - 1)
        layout.add_rect(l_idx, _snap(-s_max, grid), ry - 0.5 * w, rx + 0.5 * w, ry + 0.5 * w, "+")
        omit_dual = (0, ny)
        dual_root = (nx, 0)
    else:
        rx, ry = px(nx - 1), py(0)
        layout.add_rect(l_idx, rx - 0.5 * w, ry - 0.5 * w, _snap(core_w + s_max, grid), ry + 0.5 * w, "-")
        omit_dual = (nx, 0)
        dual_root = (0, ny)

    # Build planar dual graph on (nx+1) x (ny+1) omitting the corner where primal exits
    dual_adj: dict[tuple[int, int], list[tuple[int, int]]] = {}

    def _add_dual(u: tuple[int, int], v: tuple[int, int]) -> None:
        dual_adj.setdefault(u, []).append(v)
        dual_adj.setdefault(v, []).append(u)

    def _has_primal(a: tuple[int, int], b: tuple[int, int]) -> bool:
        return (a, b) in primal_edges or (b, a) in primal_edges

    for i in range(nx):
        for j in range(ny + 1):
            if (i, j) == omit_dual or (i + 1, j) == omit_dual:
                continue
            if 0 < j < ny and _has_primal((i, j - 1), (i, j)):
                continue
            _add_dual((i, j), (i + 1, j))

    for i in range(nx + 1):
        for j in range(ny):
            if (i, j) == omit_dual or (i, j + 1) == omit_dual:
                continue
            if 0 < i < nx and _has_primal((i - 1, j), (i, j)):
                continue
            _add_dual((i, j), (i, j + 1))

    visited = {dual_root}
    q = deque([dual_root])
    while q:
        u = q.popleft()
        for v in dual_adj.get(u, []):
            x0, y0 = dx(u[0]), dy(u[1])
            x1, y1 = dx(v[0]), dy(v[1])
            if u < v:
                layout.add_rect(l_idx, min(x0, x1) - 0.5 * w, min(y0, y1) - 0.5 * w, max(x0, x1) + 0.5 * w, max(y0, y1) + 0.5 * w, d_term)
            if v not in visited:
                visited.add(v)
                q.append(v)

    bx, by = dx(dual_root[0]), dy(dual_root[1])
    if not invert:
        layout.add_rect(l_idx, bx - 0.5 * w, by - 0.5 * w, _snap(core_w + s_max, grid), by + 0.5 * w, "-")
    else:
        layout.add_rect(l_idx, _snap(-s_max, grid), by - 0.5 * w, bx + 0.5 * w, by + 0.5 * w, "+")


def _compile_coupled_lsystem(spec: dict[str, Any], stackup: StackupConfig) -> CapacitorLayout:
    """Compile a coupled L-system primal '+' tree with its planar-dual '-' counter-electrode."""
    n_layers = min(int(spec.get("num_layers", stackup.num_layers)), stackup.num_layers)
    size_um = float(spec.get("size_um", 20.0))
    rail_w = float(spec.get("rail_width_um", 0.24))
    axiom = str(spec.get("axiom", "A"))
    rules: dict[str, str] = {str(k): str(v) for k, v in spec.get("rules", {"A": "-BF+AFA+FB-", "B": "+AF-BFB-FA+"}).items()}
    base_order = max(1, min(7, int(spec.get("order", 4))))
    auto_order = bool(spec.get("auto_order", True))
    add_vias = bool(spec.get("add_vias", True))
    grid = 0.005

    layout = CapacitorLayout(
        name=str(spec.get("name", f"decl_coupled_lsystem_{n_layers}L")),
        num_layers=n_layers,
        metadata={"topology": str(spec.get("name", "coupled_lsystem")), "ir_mode": "coupled_lsystem"},
    )
    core_w, core_h, _, _, _, _, _, s_max, _ = _add_l_rails_and_vias(
        layout, stackup, n_layers, size_um, rail_w, add_vias=add_vias, grid=grid
    )

    for l_idx in range(n_layers):
        layer = stackup.layers[l_idx]
        w = layer.min_width_um
        s = layer.min_spacing_um
        p = _snap(w + s, grid)
        origin = p
        nx = max(2, int((core_w - 2.0 * origin) // (2.0 * p)))
        ny = max(2, int((core_h - 2.0 * origin) // (2.0 * p)))

        order = base_order
        if auto_order:
            # Scale L-system order so a 2^order curve spans max(nx, ny)
            needed = max(base_order, int(math.ceil(math.log2(max(nx, ny)))))
            order = min(7, needed)

        seq = axiom
        for _ in range(order):
            seq = "".join(rules.get(ch, ch) for ch in seq)

        # Trace L-system inside [0..nx-1, 0..ny-1] avoiding cycles (spanning tree)
        gx, gy = 0, ny - 1
        ddx, ddy = (1, 0) if (l_idx % 2 == 0) else (0, -1)
        visited = {(gx, gy)}
        primal_edges: set[tuple[tuple[int, int], tuple[int, int]]] = set()

        for ch in seq:
            if ch == "F":
                nx_g, ny_g = gx + ddx, gy + ddy
                if 0 <= nx_g < nx and 0 <= ny_g < ny:
                    if (nx_g, ny_g) not in visited:
                        u, v = (gx, gy), (nx_g, ny_g)
                        primal_edges.add((min(u, v), max(u, v)))
                        visited.add((nx_g, ny_g))
                    gx, gy = nx_g, ny_g
                else:
                    ddx, ddy = -ddy, ddx
            elif ch == "+":
                ddx, ddy = -ddy, ddx
            elif ch == "-":
                ddx, ddy = ddy, -ddx

        # Complete any residual margin cells with a parity-alternating BFS (no straight comb sweeps)
        dirs = ((1, 0), (0, -1), (-1, 0), (0, 1))
        q = deque(list(visited))
        while q:
            cx, cy = q.popleft()
            rot = (cx + cy + l_idx) % 4
            for k_d in range(4):
                ox, oy = dirs[(rot + k_d) % 4]
                vx, vy = cx + ox, cy + oy
                if 0 <= vx < nx and 0 <= vy < ny and (vx, vy) not in visited:
                    u, v = (cx, cy), (vx, vy)
                    primal_edges.add((min(u, v), max(u, v)))
                    visited.add((vx, vy))
                    q.append((vx, vy))

        _emit_primal_dual_trees(layout, l_idx, w, s, core_w, core_h, s_max, primal_edges, nx, ny, origin, grid=grid)

    return layout


def _compile_field_mst(spec: dict[str, Any], stackup: StackupConfig) -> CapacitorLayout:
    """Compile a potential-field-guided Minimum Spanning Tree '+' with planar-dual '-'."""
    n_layers = min(int(spec.get("num_layers", stackup.num_layers)), stackup.num_layers)
    size_um = float(spec.get("size_um", 20.0))
    rail_w = float(spec.get("rail_width_um", 0.24))
    field_modes: list[str] = list(spec.get("field_modes", ["vortex", "dipole", "harmonic"]))
    seed = int(spec.get("seed", 42))
    add_vias = bool(spec.get("add_vias", True))
    grid = 0.005
    rng = random.Random(seed)

    layout = CapacitorLayout(
        name=str(spec.get("name", f"decl_field_mst_{n_layers}L")),
        num_layers=n_layers,
        metadata={"topology": str(spec.get("name", "field_mst")), "ir_mode": "field_mst"},
    )
    core_w, core_h, _, _, _, _, _, s_max, _ = _add_l_rails_and_vias(
        layout, stackup, n_layers, size_um, rail_w, add_vias=add_vias, grid=grid
    )

    for l_idx in range(n_layers):
        layer = stackup.layers[l_idx]
        w = layer.min_width_um
        s = layer.min_spacing_um
        p = _snap(w + s, grid)
        origin = p
        nx = max(2, int((core_w - 2.0 * origin) // (2.0 * p)))
        ny = max(2, int((core_h - 2.0 * origin) // (2.0 * p)))
        fmode = field_modes[l_idx % len(field_modes)]

        def _phi(pt: tuple[int, int]) -> float:
            px_n = pt[0] / max(1, nx - 1) - 0.5
            py_n = pt[1] / max(1, ny - 1) - 0.5
            r = math.hypot(px_n, py_n)
            theta = math.atan2(py_n, px_n)
            if fmode == "vortex":
                return math.sin(10.0 * r + 2.0 * theta)
            if fmode == "dipole":
                return math.sin(4.0 * math.pi * px_n) * math.cos(4.0 * math.pi * py_n) + 0.5 * math.cos(8.0 * r)
            if fmode == "harmonic":
                return math.cos(6.0 * math.pi * px_n + 1.5 * py_n) + math.sin(6.0 * math.pi * py_n - 1.5 * px_n)
            if fmode == "archimedean":
                return math.cos(14.0 * r + 2.0 * theta)
            if fmode == "chirped_spiral":
                return math.cos(24.0 * r * r + 2.0 * theta)
            if fmode == "chebyshev":
                return math.cos(22.0 * max(abs(px_n), abs(py_n)) + 0.5 * theta)
            if fmode == "elliptic_chebyshev":
                return math.cos(24.0 * max(0.75 * abs(px_n), 1.15 * abs(py_n)) + 0.5 * theta)
            if fmode == "diamond":
                return math.cos(20.0 * (abs(px_n) + abs(py_n)))
            if fmode == "serpentine_h":
                return py_n + 0.01 * abs(px_n)
            if fmode == "serpentine_v":
                return px_n + 0.01 * abs(py_n)
            if fmode == "squircle_l4":
                return math.cos(22.0 * ((px_n ** 4 + py_n ** 4) ** 0.25) + 0.5 * theta)
            if fmode == "hyperbolic_cross":
                return math.cos(26.0 * math.sqrt(abs(px_n * py_n) + 1e-6) + 0.3 * theta)
            if fmode == "fermat_spiral":
                return math.cos(18.0 * math.sqrt(r + 1e-6) + 2.0 * theta)
            if fmode == "chevron":
                return abs(py_n) + 0.015 * px_n
            if fmode == "octagonal_star":
                return math.cos(22.0 * max(abs(px_n), abs(py_n), 0.7071 * (abs(px_n) + abs(py_n))))
            if fmode == "penrose_5fold":
                return sum(math.cos(14.0 * (px_n * math.cos(2.0 * math.pi * k / 5.0) + py_n * math.sin(2.0 * math.pi * k / 5.0))) for k in range(5))
            if fmode == "harmonic_comb":
                return px_n + 0.25 * math.sin(4.0 * math.pi * py_n)
            if fmode == "bessel_wave":
                return math.cos(24.0 * r - 0.7854) / math.sqrt(r + 0.08) + 0.05 * px_n
            if fmode == "lissajous_fm":
                return math.cos(12.0 * math.pi * px_n + 0.5 * math.sin(4.0 * math.pi * py_n)) + 0.03 * py_n
            if fmode == "sawtooth_fold":
                return abs(((4.0 * px_n) % 2.0) - 1.0) + 0.02 * py_n
            return math.sin(8.0 * r)

        jitter = float(spec.get("jitter", 0.05))

        def _edge_weight(u: tuple[int, int], v: tuple[int, int]) -> float:
            # Follow equipotential contours (minimal |phi(u) - phi(v)|) + configurable jitter
            return abs(_phi(u) - _phi(v)) + jitter * rng.random()

        # Prim's MST from top-left (0, ny-1)
        start = (0, ny - 1)
        in_mst = {start}
        pq: list[tuple[float, tuple[int, int], tuple[int, int]]] = []
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            vx, vy = start[0] + ox, start[1] + oy
            if 0 <= vx < nx and 0 <= vy < ny:
                heapq.heappush(pq, (_edge_weight(start, (vx, vy)), start, (vx, vy)))

        primal_edges: set[tuple[tuple[int, int], tuple[int, int]]] = set()
        while pq and len(in_mst) < nx * ny:
            _, u, v = heapq.heappop(pq)
            if v in in_mst:
                continue
            in_mst.add(v)
            primal_edges.add((min(u, v), max(u, v)))
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                wx, wy = v[0] + ox, v[1] + oy
                if 0 <= wx < nx and 0 <= wy < ny and (wx, wy) not in in_mst:
                    heapq.heappush(pq, (_edge_weight(v, (wx, wy)), v, (wx, wy)))

        _emit_primal_dual_trees(
            layout, l_idx, w, s, core_w, core_h, s_max, primal_edges, nx, ny, origin,
            invert=bool(spec.get("z_invert_odd", False)) and (l_idx % 2 == 1),
            grid=grid,
        )

    return layout


def _compile_ising_labyrinth(spec: dict[str, Any], stackup: StackupConfig) -> CapacitorLayout:
    """Compile a 2D Ising-annealed domain labyrinth MST with optional odd-layer polarity inversion."""
    n_layers = min(int(spec.get("num_layers", stackup.num_layers)), stackup.num_layers)
    size_um = float(spec.get("size_um", 20.0))
    rail_w = float(spec.get("rail_width_um", 0.24))
    z_invert_odd = bool(spec.get("z_invert_odd", True))
    sweeps = max(1, min(12, int(spec.get("sweeps", 4))))
    seed = int(spec.get("seed", 42))
    add_vias = bool(spec.get("add_vias", True))
    grid = 0.005
    rng = random.Random(seed)

    layout = CapacitorLayout(
        name=str(spec.get("name", f"decl_ising_labyrinth_{n_layers}L")),
        num_layers=n_layers,
        metadata={"topology": str(spec.get("name", "ising_labyrinth")), "ir_mode": "ising_labyrinth"},
    )
    core_w, core_h, _, _, _, _, _, s_max, _ = _add_l_rails_and_vias(
        layout, stackup, n_layers, size_um, rail_w, add_vias=add_vias, grid=grid
    )

    for l_idx in range(n_layers):
        layer = stackup.layers[l_idx]
        w = layer.min_width_um
        s = layer.min_spacing_um
        p = _snap(w + s, grid)
        origin = p
        nx = max(2, int((core_w - 2.0 * origin) // (2.0 * p)))
        ny = max(2, int((core_h - 2.0 * origin) // (2.0 * p)))

        # Spin-domain coarsening (Ising anti-ferromagnetic short-range + ferromagnetic medium-range)
        spins = [[1 if rng.random() < 0.5 else -1 for _ in range(ny)] for _ in range(nx)]
        for _ in range(sweeps):
            for i in range(nx):
                for j in range(ny):
                    s_near = sum(spins[i + ox][j + oy] for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                                 if 0 <= i + ox < nx and 0 <= j + oy < ny)
                    s_far = sum(spins[i + ox][j + oy] for ox, oy in ((2, 0), (-2, 0), (0, 2), (0, -2))
                                if 0 <= i + ox < nx and 0 <= j + oy < ny)
                    # Competing interactions create Turing/Ising labyrinth stripes
                    spins[i][j] = 1 if (s_near - 0.6 * s_far) >= 0 else -1

        def _w_ising(u: tuple[int, int], v: tuple[int, int]) -> float:
            same_spin = 0.0 if spins[u[0]][u[1]] == spins[v[0]][v[1]] else 1.0
            return same_spin + 0.1 * rng.random()

        inv = z_invert_odd and (l_idx % 2 == 1)
        start = (nx - 1, 0) if inv else (0, ny - 1)
        in_mst = {start}
        pq: list[tuple[float, tuple[int, int], tuple[int, int]]] = []
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            vx, vy = start[0] + ox, start[1] + oy
            if 0 <= vx < nx and 0 <= vy < ny:
                heapq.heappush(pq, (_w_ising(start, (vx, vy)), start, (vx, vy)))

        primal_edges: set[tuple[tuple[int, int], tuple[int, int]]] = set()
        while pq and len(in_mst) < nx * ny:
            _, u, v = heapq.heappop(pq)
            if v in in_mst:
                continue
            in_mst.add(v)
            primal_edges.add((min(u, v), max(u, v)))
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                wx, wy = v[0] + ox, v[1] + oy
                if 0 <= wx < nx and 0 <= wy < ny and (wx, wy) not in in_mst:
                    heapq.heappush(pq, (_w_ising(v, (wx, wy)), v, (wx, wy)))

        _emit_primal_dual_trees(
            layout, l_idx, w, s, core_w, core_h, s_max, primal_edges, nx, ny, origin, invert=inv, grid=grid
        )

    return layout


def _compile_geodesic_forest(spec: dict[str, Any], stackup: StackupConfig) -> CapacitorLayout:
    """Compile a multi-root interleaved '+'/'-' geodesic forest at native pitch for ultra-low R_s."""
    n_layers = min(int(spec.get("num_layers", stackup.num_layers)), stackup.num_layers)
    size_um = float(spec.get("size_um", 20.0))
    rail_w = float(spec.get("rail_width_um", 0.24))
    z_invert_odd = bool(spec.get("z_invert_odd", False))
    root_stride = max(2, int(spec.get("root_stride", 2)))
    seed = int(spec.get("seed", 42))
    add_vias = bool(spec.get("add_vias", True))
    grid = 0.005
    rng = random.Random(seed)

    layout = CapacitorLayout(
        name=str(spec.get("name", f"decl_geodesic_forest_{n_layers}L")),
        num_layers=n_layers,
        metadata={"topology": str(spec.get("name", "geodesic_forest")), "ir_mode": "geodesic_forest"},
    )
    core_w, core_h, _, _, _, _, _, s_max, _ = _add_l_rails_and_vias(
        layout, stackup, n_layers, size_um, rail_w, add_vias=add_vias, grid=grid
    )

    for l_idx in range(n_layers):
        layer = stackup.layers[l_idx]
        w = layer.min_width_um
        s = layer.min_spacing_um
        p = _snap(w + s, grid)
        origin = _snap(0.5 * w + s, grid)
        nx = max(4, int((core_w - 2.0 * origin) // p) + 1)
        ny = max(4, int((core_h - 2.0 * origin) // p) + 1)

        def cx(i: int) -> float:
            return _snap(origin + i * p, grid)

        def cy(j: int) -> float:
            return _snap(origin + j * p, grid)

        owner: list[list[str]] = [["" for _ in range(ny)] for _ in range(nx)]
        pq: list[tuple[float, str, int, int, int, int]] = []

        # Multi-root seeds along left '+' L-rail and right '-' L-rail (keep 2-cell clearance at top/bottom corners)
        for j in range(1, ny - 1, root_stride):
            owner[0][j] = "+"
            layout.add_rect(l_idx, _snap(-s_max, grid), cy(j) - 0.5 * w, cx(0) + 0.5 * w, cy(j) + 0.5 * w, "+")
            heapq.heappush(pq, (0.0, "+", 0, j, 1, j))

        for j in range(2, ny - 1, root_stride):
            if j < ny - 1:
                owner[nx - 1][j] = "-"
                layout.add_rect(l_idx, cx(nx - 1) - 0.5 * w, cy(j) - 0.5 * w, _snap(core_w + s_max, grid), cy(j) + 0.5 * w, "-")
                heapq.heappush(pq, (0.0, "-", nx - 1, j, nx - 2, j))

        def _can_claim(ti: int, tj: int, term: str) -> bool:
            if not (0 <= ti < nx and 0 <= tj < ny) or owner[ti][tj] != "":
                return False
            opp = "-" if term == "+" else "+"
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ni, nj = ti + ox, tj + oy
                if 0 <= ni < nx and 0 <= nj < ny and owner[ni][nj] == opp:
                    return False
            return True

        while pq:
            cost, term, pi, pj, ti, tj = heapq.heappop(pq)
            if not _can_claim(ti, tj, term):
                continue
            owner[ti][tj] = term
            x0, y0 = cx(pi), cy(pj)
            x1, y1 = cx(ti), cy(tj)
            layout.add_rect(l_idx, min(x0, x1) - 0.5 * w, min(y0, y1) - 0.5 * w, max(x0, x1) + 0.5 * w, max(y0, y1) + 0.5 * w, term)
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ni, nj = ti + ox, tj + oy
                if _can_claim(ni, nj, term):
                    # Geodesic wave with harmonic curl for non-straight interleaved branches
                    wave = 0.4 * math.sin(0.35 * ni + 0.25 * nj + l_idx)
                    step_cost = 1.0 + wave + 0.35 * rng.random()
                    heapq.heappush(pq, (cost + step_cost, term, ti, tj, ni, nj))

        _ = z_invert_odd  # reserved for future layer-alternating variant

    return layout


def _compile_multigrid_mst(spec: dict[str, Any], stackup: StackupConfig) -> CapacitorLayout:
    """Compile a parallel-fed multi-column equipotential MST with via-strapped internal spines."""
    n_layers = min(int(spec.get("num_layers", stackup.num_layers)), stackup.num_layers)
    size_um = float(spec.get("size_um", 20.0))
    rail_w = float(spec.get("rail_width_um", 0.24))
    gx = max(2, min(10, int(spec.get("gx", 3))))
    gy = max(1, min(10, int(spec.get("gy", 1))))
    z_invert_odd = bool(spec.get("z_invert_odd", True))
    field_modes: list[str] = list(spec.get("field_modes", ["vortex", "dipole", "harmonic"]))
    seed = int(spec.get("seed", 42))
    add_vias = bool(spec.get("add_vias", True))
    grid = 0.005
    rng = random.Random(seed)

    layout = CapacitorLayout(
        name=str(spec.get("name", f"decl_multigrid_mst_{n_layers}L")),
        num_layers=n_layers,
        metadata={"topology": str(spec.get("name", "multigrid_mst")), "ir_mode": "multigrid_mst"},
    )
    core_w, core_h, _, _, _, _, rail_w_eff, s_max, _ = _add_l_rails_and_vias(
        layout, stackup, n_layers, size_um, rail_w, add_vias=add_vias, grid=grid
    )

    spine_w = max(
        max(l.min_width_um for l in stackup.layers[:n_layers]),
        _snap(0.7 * rail_w_eff, grid),
    )
    if add_vias and n_layers > 1 and stackup.vias:
        min_pad = max(v.size_um + 2.0 * v.min_enclosure_um for v in stackup.vias[: n_layers - 1])
        spine_w = max(spine_w, _snap(min_pad, grid))

    # Partition core_w into gx parallel vertical columns separated by (-, +) via-strapped spine pairs
    gap_total = (gx - 1) * (2.0 * spine_w + 3.0 * s_max)
    col_w = _snap((core_w - gap_total) / gx, grid)

    for col in range(gx):
        cx0 = _snap(col * (col_w + 2.0 * spine_w + 3.0 * s_max), grid)
        cx1 = _snap(core_w if col == gx - 1 else cx0 + col_w, grid)

        # Add internal (-, +) via-strapped spine pair to the right of column `col`
        if col < gx - 1:
            mx0 = _snap(cx1 + s_max, grid)
            mx1 = _snap(mx0 + spine_w, grid)
            px0 = _snap(mx1 + s_max, grid)
            px1 = _snap(px0 + spine_w, grid)
            for l_idx in range(n_layers):
                layout.add_rect(l_idx, mx0, _snap(-s_max, grid), mx1, core_h, "-")
                layout.add_rect(l_idx, px0, 0.0, px1, _snap(core_h + s_max, grid), "+")
            if add_vias and n_layers > 1:
                for l_idx in range(n_layers - 1):
                    vr = stackup.via_between(l_idx)
                    if vr is None:
                        continue
                    step_v = _snap(vr.size_um + vr.min_spacing_um + 0.02, grid)
                    pos = 0.25
                    while pos <= core_h - 0.25:
                        layout.add_via(l_idx, _snap(mx0 + 0.5 * spine_w, grid), _snap(pos, grid), vr.size_um, "-")
                        layout.add_via(l_idx, _snap(px0 + 0.5 * spine_w, grid), _snap(pos, grid), vr.size_um, "+")
                        pos += step_v

        bw = cx1 - cx0
        gap_y = _snap(2.0 * s_max, grid) if gy > 1 else 0.0
        row_h = _snap((core_h - (gy - 1) * gap_y) / gy, grid)
        for row in range(gy):
            cy0 = _snap(row * (row_h + gap_y), grid)
            cy1 = _snap(core_h if row == gy - 1 else cy0 + row_h, grid)
            bh = cy1 - cy0
            for l_idx in range(n_layers):
                layer = stackup.layers[l_idx]
                w = layer.min_width_um
                s = layer.min_spacing_um
                p = _snap(w + s, grid)
                origin = p
                nx = max(2, int((bw - 2.0 * origin) // (2.0 * p)))
                ny = max(2, int((bh - 2.0 * origin) // (2.0 * p)))
                fmode = field_modes[(l_idx + col + row) % len(field_modes)]
                inv = z_invert_odd and (l_idx % 2 == 1)

                def _phi(pt: tuple[int, int]) -> float:
                    px_n = pt[0] / max(1, nx - 1) - 0.5
                    py_n = pt[1] / max(1, ny - 1) - 0.5
                    r = math.hypot(px_n, py_n)
                    theta = math.atan2(py_n, px_n)
                    if fmode == "vortex":
                        return math.sin(8.0 * r + 2.0 * theta)
                    if fmode == "dipole":
                        return math.sin(3.0 * math.pi * px_n) * math.cos(3.0 * math.pi * py_n) + 0.4 * math.cos(6.0 * r)
                    if fmode == "archimedean":
                        return math.cos(14.0 * r + 2.0 * theta)
                    if fmode == "chebyshev":
                        return math.cos(22.0 * max(abs(px_n), abs(py_n)) + 0.5 * theta)
                    if fmode == "saddle":
                        return math.cos(10.0 * (px_n * px_n - py_n * py_n)) + 0.5 * math.sin(8.0 * r)
                    if fmode == "moire":
                        ang = 0.35 * (l_idx + 1)
                        rx_m = px_n * math.cos(ang) - py_n * math.sin(ang)
                        ry_m = px_n * math.sin(ang) + py_n * math.cos(ang)
                        return math.cos(5.0 * math.pi * px_n) + math.cos(5.0 * math.pi * rx_m) + 0.5 * math.sin(4.0 * math.pi * ry_m)
                    if fmode == "serpentine_h":
                        return py_n + 0.01 * abs(px_n)
                    if fmode == "serpentine_v":
                        return px_n + 0.01 * abs(py_n)
                    if fmode == "squircle_l4":
                        return math.cos(22.0 * ((px_n ** 4 + py_n ** 4) ** 0.25) + 0.5 * theta)
                    if fmode == "hyperbolic_cross":
                        return math.cos(26.0 * math.sqrt(abs(px_n * py_n) + 1e-6) + 0.3 * theta)
                    if fmode == "fermat_spiral":
                        return math.cos(18.0 * math.sqrt(r + 1e-6) + 2.0 * theta)
                    if fmode == "diamond":
                        return math.cos(20.0 * (abs(px_n) + abs(py_n)))
                    if fmode == "chevron":
                        return abs(py_n) + 0.015 * px_n
                    if fmode == "octagonal_star":
                        return math.cos(22.0 * max(abs(px_n), abs(py_n), 0.7071 * (abs(px_n) + abs(py_n))))
                    if fmode == "penrose_5fold":
                        return sum(math.cos(14.0 * (px_n * math.cos(2.0 * math.pi * k / 5.0) + py_n * math.sin(2.0 * math.pi * k / 5.0))) for k in range(5))
                    if fmode == "harmonic_comb":
                        return px_n + 0.25 * math.sin(4.0 * math.pi * py_n)
                    if fmode == "bessel_wave":
                        return math.cos(24.0 * r - 0.7854) / math.sqrt(r + 0.08) + 0.05 * px_n
                    if fmode == "lissajous_fm":
                        return math.cos(12.0 * math.pi * px_n + 0.5 * math.sin(4.0 * math.pi * py_n)) + 0.03 * py_n
                    if fmode == "sawtooth_fold":
                        return abs(((4.0 * px_n) % 2.0) - 1.0) + 0.02 * py_n
                    return math.cos(4.0 * math.pi * px_n + py_n) + math.sin(4.0 * math.pi * py_n - px_n)

                jitter_mg = float(spec.get("jitter", 0.04))

                start = (nx - 1, 0) if inv else (0, ny - 1)
                in_mst = {start}
                pq: list[tuple[float, tuple[int, int], tuple[int, int]]] = []
                for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    vx, vy = start[0] + ox, start[1] + oy
                    if 0 <= vx < nx and 0 <= vy < ny:
                        w_e = abs(_phi(start) - _phi((vx, vy))) + jitter_mg * rng.random()
                        heapq.heappush(pq, (w_e, start, (vx, vy)))

                primal_edges: set[tuple[tuple[int, int], tuple[int, int]]] = set()
                while pq and len(in_mst) < nx * ny:
                    _, u, v = heapq.heappop(pq)
                    if v in in_mst:
                        continue
                    in_mst.add(v)
                    primal_edges.add((min(u, v), max(u, v)))
                    for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        wx, wy = v[0] + ox, v[1] + oy
                        if 0 <= wx < nx and 0 <= wy < ny and (wx, wy) not in in_mst:
                            w_e = abs(_phi(v) - _phi((wx, wy))) + jitter_mg * rng.random()
                            heapq.heappush(pq, (w_e, v, (wx, wy)))

                # Emit primal-dual trees shifted by (cx0, cy0) into sub-cell [cx0, cx1] x [cy0, cy1]
                p_term: Terminal = "-" if inv else "+"
                d_term: Terminal = "+" if inv else "-"

                def _px(i: int) -> float:
                    return _snap(cx0 + origin + (2 * i + 1) * p, grid)

                def _py(j: int) -> float:
                    return _snap(cy0 + origin + (2 * j + 1) * p, grid)

                def _dx(i: int) -> float:
                    return _snap(cx0 + origin + 2 * i * p, grid)

                def _dy(j: int) -> float:
                    return _snap(cy0 + origin + 2 * j * p, grid)

                for (i0, j0), (i1, j1) in primal_edges:
                    x0, y0 = _px(i0), _py(j0)
                    x1, y1 = _px(i1), _py(j1)
                    layout.add_rect(l_idx, min(x0, x1) - 0.5 * w, min(y0, y1) - 0.5 * w, max(x0, x1) + 0.5 * w, max(y0, y1) + 0.5 * w, p_term)

                if not inv:
                    rx, ry = _px(0), _py(ny - 1)
                    layout.add_rect(l_idx, _snap(cx0 - s_max, grid), ry - 0.5 * w, rx + 0.5 * w, ry + 0.5 * w, "+")
                    omit_dual, dual_root = (0, ny), (nx, 0)
                else:
                    rx, ry = _px(nx - 1), _py(0)
                    layout.add_rect(l_idx, rx - 0.5 * w, ry - 0.5 * w, _snap(cx1 + s_max, grid), ry + 0.5 * w, "-")
                    omit_dual, dual_root = (nx, 0), (0, ny)

                dual_adj: dict[tuple[int, int], list[tuple[int, int]]] = {}
                for i in range(nx):
                    for j in range(ny + 1):
                        if (i, j) == omit_dual or (i + 1, j) == omit_dual:
                            continue
                        if 0 < j < ny and (((i, j - 1), (i, j)) in primal_edges or ((i, j), (i, j - 1)) in primal_edges):
                            continue
                        dual_adj.setdefault((i, j), []).append((i + 1, j))
                        dual_adj.setdefault((i + 1, j), []).append((i, j))
                for i in range(nx + 1):
                    for j in range(ny):
                        if (i, j) == omit_dual or (i, j + 1) == omit_dual:
                            continue
                        if 0 < i < nx and (((i - 1, j), (i, j)) in primal_edges or ((i, j), (i - 1, j)) in primal_edges):
                            continue
                        dual_adj.setdefault((i, j), []).append((i, j + 1))
                        dual_adj.setdefault((i, j + 1), []).append((i, j))

                visited = {dual_root}
                q = deque([dual_root])
                while q:
                    u = q.popleft()
                    for v in dual_adj.get(u, []):
                        x0, y0 = _dx(u[0]), _dy(u[1])
                        x1, y1 = _dx(v[0]), _dy(v[1])
                        if u < v:
                            layout.add_rect(l_idx, min(x0, x1) - 0.5 * w, min(y0, y1) - 0.5 * w, max(x0, x1) + 0.5 * w, max(y0, y1) + 0.5 * w, d_term)
                        if v not in visited:
                            visited.add(v)
                            q.append(v)

                bx, by = _dx(dual_root[0]), _dy(dual_root[1])
                if not inv:
                    layout.add_rect(l_idx, bx - 0.5 * w, by - 0.5 * w, _snap(cx1 + s_max, grid), by + 0.5 * w, "-")
                else:
                    layout.add_rect(l_idx, _snap(cx0 - s_max, grid), by - 0.5 * w, bx + 0.5 * w, by + 0.5 * w, "+")

    return layout


def _compile_multigrid_comb(spec: dict[str, Any], stackup: StackupConfig) -> CapacitorLayout:
    """Compile a parallel-fed multi-column native-pitch comb/woven array with via-strapped spines."""
    n_layers = min(int(spec.get("num_layers", stackup.num_layers)), stackup.num_layers)
    size_um = float(spec.get("size_um", 20.0))
    rail_w = float(spec.get("rail_width_um", 0.24))
    gx = max(1, min(12, int(spec.get("gx", 3))))
    z_invert_odd = bool(spec.get("z_invert_odd", True))
    m2_orthogonal = bool(spec.get("m2_orthogonal", False))
    add_vias = bool(spec.get("add_vias", True))
    grid = 0.005

    layout = CapacitorLayout(
        name=str(spec.get("name", f"decl_multigrid_comb_{n_layers}L")),
        num_layers=n_layers,
        metadata={"topology": str(spec.get("name", "multigrid_comb")), "ir_mode": "multigrid_comb"},
    )
    core_w, core_h, _, _, _, _, rail_w_eff, s_max, _ = _add_l_rails_and_vias(
        layout, stackup, n_layers, size_um, rail_w, add_vias=add_vias, grid=grid
    )

    spine_w = max(
        max(l.min_width_um for l in stackup.layers[:n_layers]),
        _snap(0.7 * rail_w_eff, grid),
    )
    if add_vias and n_layers > 1 and stackup.vias:
        min_pad = max(v.size_um + 2.0 * v.min_enclosure_um for v in stackup.vias[: n_layers - 1])
        spine_w = max(spine_w, _snap(min_pad, grid))

    gap_total = (gx - 1) * (2.0 * spine_w + 3.0 * s_max)
    col_w = _snap((core_w - gap_total) / gx, grid)

    for col in range(gx):
        cx0 = _snap(col * (col_w + 2.0 * spine_w + 3.0 * s_max), grid)
        cx1 = _snap(core_w if col == gx - 1 else cx0 + col_w, grid)

        if col < gx - 1:
            mx0 = _snap(cx1 + s_max, grid)
            mx1 = _snap(mx0 + spine_w, grid)
            px0 = _snap(mx1 + s_max, grid)
            px1 = _snap(px0 + spine_w, grid)
            for l_idx in range(n_layers):
                layout.add_rect(l_idx, mx0, _snap(-s_max, grid), mx1, core_h, "-")
                layout.add_rect(l_idx, px0, 0.0, px1, _snap(core_h + s_max, grid), "+")
            if add_vias and n_layers > 1:
                for l_idx in range(n_layers - 1):
                    vr = stackup.via_between(l_idx)
                    if vr is None:
                        continue
                    step_v = _snap(vr.size_um + vr.min_spacing_um + 0.02, grid)
                    pos = 0.25
                    while pos <= core_h - 0.25:
                        layout.add_via(l_idx, _snap(mx0 + 0.5 * spine_w, grid), _snap(pos, grid), vr.size_um, "-")
                        layout.add_via(l_idx, _snap(px0 + 0.5 * spine_w, grid), _snap(pos, grid), vr.size_um, "+")
                        pos += step_v

        for l_idx in range(n_layers):
            layer = stackup.layers[l_idx]
            w = layer.min_width_um
            s = layer.min_spacing_um
            p = _snap(w + s, grid)
            inv = z_invert_odd and (l_idx % 2 == 1)

            if m2_orthogonal and l_idx == 1:
                x_pos = _snap(cx0 + s, grid)
                k = 0
                while x_pos + w <= _snap(cx1 - s, grid) + 1e-9:
                    is_plus = (k % 2 == 0) ^ inv
                    if is_plus:
                        layout.add_rect(l_idx, x_pos, _snap(s, grid), _snap(x_pos + w, grid), _snap(core_h + s_max, grid), "+")
                    else:
                        layout.add_rect(l_idx, x_pos, _snap(-s_max, grid), _snap(x_pos + w, grid), _snap(core_h - s, grid), "-")
                    x_pos = _snap(x_pos + p, grid)
                    k += 1
            else:
                y_pos = _snap(s, grid)
                k = 0
                while y_pos + w <= _snap(core_h - s, grid) + 1e-9:
                    is_plus = (k % 2 == 0) ^ inv
                    if is_plus:
                        layout.add_rect(l_idx, _snap(cx0 - s_max, grid), y_pos, _snap(cx1 - s, grid), _snap(y_pos + w, grid), "+")
                    else:
                        layout.add_rect(l_idx, _snap(cx0 + s, grid), y_pos, _snap(cx1 + s_max, grid), _snap(y_pos + w, grid), "-")
                    y_pos = _snap(y_pos + p, grid)
                    k += 1

    return layout


def compile_topology_spec(spec: dict[str, Any] | str | Path, stackup: StackupConfig) -> CapacitorLayout:
    """Compile a declarative topology spec (dict or JSON path) into ``CapacitorLayout``."""
    if isinstance(spec, (str, Path)):
        spec_dict: dict[str, Any] = json.loads(Path(spec).read_text(encoding="utf-8"))
    else:
        spec_dict = dict(spec)

    mode = str(spec_dict.get("mode", "unit_cell_tiling"))
    if mode == "unit_cell_tiling":
        return _compile_unit_cell_tiling(spec_dict, stackup)
    if mode == "lsystem":
        return _compile_lsystem(spec_dict, stackup)
    if mode == "routing_graph":
        return _compile_routing_graph(spec_dict, stackup)
    if mode == "mortise_tenon":
        return _compile_mortise_tenon(spec_dict, stackup)
    if mode == "tiled_spiral":
        return _compile_tiled_spiral(spec_dict, stackup)
    if mode == "chord_fractal":
        return _compile_chord_fractal(spec_dict, stackup)
    if mode == "recursive_partition":
        return _compile_recursive_partition(spec_dict, stackup)
    if mode == "coupled_lsystem":
        return _compile_coupled_lsystem(spec_dict, stackup)
    if mode == "field_mst":
        return _compile_field_mst(spec_dict, stackup)
    if mode == "ising_labyrinth":
        return _compile_ising_labyrinth(spec_dict, stackup)
    if mode == "geodesic_forest":
        return _compile_geodesic_forest(spec_dict, stackup)
    if mode == "multigrid_mst":
        return _compile_multigrid_mst(spec_dict, stackup)
    if mode == "multigrid_comb":
        return _compile_multigrid_comb(spec_dict, stackup)
    raise ValueError(f"Unsupported declarative topology mode: {mode!r}")
