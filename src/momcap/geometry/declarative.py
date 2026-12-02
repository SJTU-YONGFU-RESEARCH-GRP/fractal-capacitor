"""Declarative topology IR and compiler for 1-to-3-layer MOM capacitors.

Decouples topological exploration from hand-coded Python generator files by
compiling compact JSON/dict specifications (unit-cell tiling with symmetries,
L-system grammars, or Manhattan routing graphs) into DRC-checkable
``CapacitorLayout`` objects.
"""

from __future__ import annotations

import json
import math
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
    raise ValueError(f"Unsupported declarative topology mode: {mode!r}")
