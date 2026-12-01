"""3D voxel / checkerboard / woven MOM generators and connectivity-preserving mutations."""

from __future__ import annotations

from collections import deque
from typing import Literal

import numpy as np

from momcap.geometry.base import CapacitorLayout, Port
from momcap.stackup import StackupConfig

VoxelPattern = Literal["woven", "checkerboard"]


def is_voxel_grid_valid(grid: np.ndarray) -> bool:
    """Check that a 3D voxel grid {0, 1 (+), -1 (-)} has >=1-cell 8-neighbor separation
    between '+' and '-', and that both '+' and '-' each form a single 3D connected component.
    """
    nz, ny, nx = grid.shape
    plus_mask = (grid == 1)
    minus_mask = (grid == -1)
    if not plus_mask.any() or not minus_mask.any():
        return False

    # Same-layer 8-neighbor separation between '+' and '-'
    for z in range(nz):
        p = plus_mask[z]
        m = minus_mask[z]
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ys = slice(max(0, dy), ny + min(0, dy))
                xs = slice(max(0, dx), nx + min(0, dx))
                bys = slice(max(0, -dy), ny + min(0, -dy))
                bxs = slice(max(0, -dx), nx + min(0, -dx))
                if np.any(p[ys, xs] & m[bys, bxs]):
                    return False

    # 3D 6-neighbor connectivity (4-neighbor in-plane + vertical z+/-1)
    for val in (1, -1):
        coords = np.argwhere(grid == val)
        total = len(coords)
        start = tuple(int(c) for c in coords[0])
        visited = {start}
        q = deque([start])
        while q:
            z, y, x = q.popleft()
            for dz, dy, dx in (
                (0, -1, 0),
                (0, 1, 0),
                (0, 0, -1),
                (0, 0, 1),
                (-1, 0, 0),
                (1, 0, 0),
            ):
                nz_, ny_, nx_ = z + dz, y + dy, x + dx
                if 0 <= nz_ < nz and 0 <= ny_ < ny and 0 <= nx_ < nx:
                    if (nz_, ny_, nx_) not in visited and grid[nz_, ny_, nx_] == val:
                        visited.add((nz_, ny_, nx_))
                        q.append((nz_, ny_, nx_))
        if len(visited) != total:
            return False

    return True


def mutate_voxel_grid(
    grid: np.ndarray,
    rng: np.random.Generator,
    max_attempts: int = 128,
) -> np.ndarray | None:
    """Propose a single-voxel mutation in {0, 1, -1} that preserves DRC spacing & 3D connectivity.

    Protects the outer boundary rails (y in {0, ny-1} or x in {0, nx-1}) to keep ports anchored.
    """
    nz, ny, nx = grid.shape
    if ny < 5 or nx < 5:
        return None

    for _ in range(max_attempts):
        z = int(rng.integers(0, nz))
        y = int(rng.integers(2, ny - 2))
        x = int(rng.integers(2, nx - 2))
        cur = int(grid[z, y, x])
        choices = [v for v in (0, 1, -1) if v != cur]
        nxt = int(choices[int(rng.integers(0, len(choices)))])
        cand = grid.copy()
        cand[z, y, x] = nxt
        if is_voxel_grid_valid(cand):
            return cand
    return None


def generate_3d_woven_grid(num_layers: int, size: int = 13) -> np.ndarray:
    """Build a 1-to-3-layer 3D woven/checkerboard grid in {0, 1 (+), -1 (-)}.

    - Layer 0 (and 2): horizontal alternating '+' (from left rail) and '-' (from right rail).
    - Layer 1: vertical alternating '+' (from bottom rail) and '-' (from top rail).
    The perimeter has '+' on bottom/left (with corner gap) and '-' on top/right so all
    layers connect cleanly via vias without shorts.
    """
    if size < 7:
        raise ValueError("size must be >= 7")
    if size % 2 == 0:
        size += 1  # odd size keeps rails symmetric

    grid = np.zeros((num_layers, size, size), dtype=np.int8)

    for z in range(num_layers):
        # Corner-separated L-shaped perimeter rails:
        # '+' owns left (x=0, y=0..size-3) and bottom (y=0, x=0..size-3)
        # '-' owns right (x=size-1, y=2..size-1) and top (y=size-1, x=2..size-1)
        grid[z, 0 : size - 2, 0] = 1
        grid[z, 0, 0 : size - 2] = 1
        grid[z, 2:size, size - 1] = -1
        grid[z, size - 1, 2:size] = -1

        if z % 2 == 0:
            # Horizontal fingers inside [2..size-3] x [2..size-3]
            for row_idx, y in enumerate(range(2, size - 2, 2)):
                if row_idx % 2 == 0:
                    grid[z, y, 1 : size - 2] = 1
                else:
                    grid[z, y, 2 : size - 1] = -1
        else:
            # Vertical fingers inside [2..size-3] x [2..size-3]
            for col_idx, x in enumerate(range(2, size - 2, 2)):
                if col_idx % 2 == 0:
                    grid[z, 1 : size - 2, x] = 1
                else:
                    grid[z, 2 : size - 1, x] = -1

    return grid


def generate_3d_checkerboard_grid(num_layers: int, size: int = 13) -> np.ndarray:
    """Build a 3D checkerboard grid where '+' and '-' alternate in both X and Y on odd layers,
    bridged to alternating bus rails so every voxel is 3D-connected.
    """
    if size < 7:
        raise ValueError("size must be >= 7")
    if size % 2 == 0:
        size += 1

    grid = generate_3d_woven_grid(num_layers=num_layers, size=size)
    # On middle/top layers (z >= 1), punch checkerboard teeth between adjacent bars
    # while preserving 8-neighbor separation and 3D connectivity.
    for z in range(num_layers):
        for y in range(2, size - 2, 2):
            for x in range(2, size - 2, 2):
                # Checkerboard polarity at even (x, y) intersections
                polarity = 1 if ((x // 2 + y // 2 + z) % 2 == 0) else -1
                if grid[z, y, x] == 0:
                    cand = grid.copy()
                    cand[z, y, x] = polarity
                    if is_voxel_grid_valid(cand):
                        grid = cand
    return grid


def voxel_grid_to_layout(
    grid: np.ndarray,
    stackup: StackupConfig,
    add_vias: bool = True,
    name: str = "voxel_mom",
    metadata: dict[str, object] | None = None,
) -> CapacitorLayout:
    """Convert a validated 3D voxel grid to a DRC-clean CapacitorLayout."""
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
        grid=grid,
        pitch_um=cell_um,
        fill_um=cell_um,
        add_vias=add_vias,
        via_size_um=via_size,
        merge_runs=True,
        metadata=metadata or {"topology": "voxel"},
    )
    # Filter vias to obey via min_spacing
    if layout.vias and stackup.vias:
        filtered = []
        for lower_idx in range(stackup.num_layers - 1):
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
                    filtered.append(v)
                    placed.append((cx, cy))
        layout.vias = filtered

    layout.ports = []
    for term, p_name in (("+", "P_plus"), ("-", "P_minus")):
        for r in layout.rects:
            if r.terminal == term:
                layout.ports.append(Port(name=p_name, terminal=term, layer_idx=r.layer_idx, x=r.cx, y=r.cy))
                break
    return layout


def generate_voxel_mom(
    stackup: StackupConfig,
    size: int = 13,
    pattern: VoxelPattern = "woven",
    add_vias: bool = True,
    name: str | None = None,
) -> CapacitorLayout:
    """Generate a 1-to-3-layer 3D woven or checkerboard voxel MOM capacitor."""
    if pattern == "woven":
        grid = generate_3d_woven_grid(stackup.num_layers, size=size)
    elif pattern == "checkerboard":
        grid = generate_3d_checkerboard_grid(stackup.num_layers, size=size)
    else:
        raise ValueError(f"Unknown voxel pattern: {pattern}")

    return voxel_grid_to_layout(
        grid=grid,
        stackup=stackup,
        add_vias=add_vias,
        name=name or f"voxel_{pattern}_{stackup.num_layers}L_s{size}",
        metadata={"topology": f"voxel_{pattern}", "size": size},
    )
