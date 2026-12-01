"""Unified 1-to-3-layer capacitor layout representation and voxel conversion."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

import numpy as np

Terminal = Literal["+", "-", "shield"]


@dataclass(frozen=True)
class Rect:
    """Axis-aligned 2D rectangle on a metal layer (coordinates in um)."""

    layer_idx: int
    x0: float
    y0: float
    x1: float
    y1: float
    terminal: Terminal

    def __post_init__(self) -> None:
        if self.x1 <= self.x0 or self.y1 <= self.y0:
            raise ValueError(f"Invalid rectangle bounds: ({self.x0}, {self.y0}) -> ({self.x1}, {self.y1})")

    @property
    def width(self) -> float:
        return self.x1 - self.x0

    @property
    def height(self) -> float:
        return self.y1 - self.y0

    @property
    def min_dim(self) -> float:
        return min(self.width, self.height)

    @property
    def area(self) -> float:
        return self.width * self.height

    @property
    def cx(self) -> float:
        return 0.5 * (self.x0 + self.x1)

    @property
    def cy(self) -> float:
        return 0.5 * (self.y0 + self.y1)

    def overlaps(self, other: Rect, tol: float = 1e-9) -> bool:
        return (
            self.x0 < other.x1 - tol
            and self.x1 > other.x0 + tol
            and self.y0 < other.y1 - tol
            and self.y1 > other.y0 + tol
        )

    def touches_or_overlaps(self, other: Rect, tol: float = 1e-9) -> bool:
        return (
            self.x0 <= other.x1 + tol
            and self.x1 >= other.x0 - tol
            and self.y0 <= other.y1 + tol
            and self.y1 >= other.y0 - tol
        )

    def edge_distance(self, other: Rect) -> float:
        """Euclidean distance between two rectangles (0.0 if touching or overlapping)."""
        dx = max(0.0, max(self.x0 - other.x1, other.x0 - self.x1))
        dy = max(0.0, max(self.y0 - other.y1, other.y0 - self.y1))
        return float(np.hypot(dx, dy))

    def overlap_area(self, other: Rect) -> float:
        ox = max(0.0, min(self.x1, other.x1) - max(self.x0, other.x0))
        oy = max(0.0, min(self.y1, other.y1) - max(self.y0, other.y0))
        return ox * oy

    def contains_rect(self, other: Rect, tol: float = 1e-9) -> bool:
        return (
            self.x0 <= other.x0 + tol
            and self.y0 <= other.y0 + tol
            and self.x1 >= other.x1 - tol
            and self.y1 >= other.y1 - tol
        )


@dataclass(frozen=True)
class Via:
    """Square or rectangular via connecting layer `lower_idx` and `lower_idx + 1`."""

    lower_idx: int
    x0: float
    y0: float
    x1: float
    y1: float
    terminal: Terminal

    def __post_init__(self) -> None:
        if self.x1 <= self.x0 or self.y1 <= self.y0:
            raise ValueError(f"Invalid via bounds: ({self.x0}, {self.y0}) -> ({self.x1}, {self.y1})")

    @property
    def width(self) -> float:
        return self.x1 - self.x0

    @property
    def height(self) -> float:
        return self.y1 - self.y0

    @property
    def as_rect(self) -> Rect:
        return Rect(
            layer_idx=self.lower_idx,
            x0=self.x0,
            y0=self.y0,
            x1=self.x1,
            y1=self.y1,
            terminal=self.terminal,
        )


@dataclass(frozen=True)
class Port:
    """Terminal excitation port location."""

    name: str
    terminal: Terminal
    layer_idx: int
    x: float
    y: float


@dataclass
class CapacitorLayout:
    """Unified 1-to-3-layer MOM capacitor layout."""

    name: str
    num_layers: int
    rects: list[Rect] = field(default_factory=list)
    vias: list[Via] = field(default_factory=list)
    ports: list[Port] = field(default_factory=list)
    metadata: dict[str, object] = field(default_factory=dict)

    def add_rect(
        self,
        layer_idx: int,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        terminal: Terminal,
    ) -> Rect:
        if not (0 <= layer_idx < self.num_layers):
            raise ValueError(f"layer_idx {layer_idx} out of range [0, {self.num_layers})")
        r = Rect(layer_idx=layer_idx, x0=x0, y0=y0, x1=x1, y1=y1, terminal=terminal)
        self.rects.append(r)
        return r

    def add_via(
        self,
        lower_idx: int,
        cx: float,
        cy: float,
        size: float,
        terminal: Terminal,
    ) -> Via:
        if not (0 <= lower_idx < self.num_layers - 1):
            raise ValueError(f"lower_idx {lower_idx} out of range [0, {self.num_layers - 1})")
        half = 0.5 * size
        v = Via(
            lower_idx=lower_idx,
            x0=cx - half,
            y0=cy - half,
            x1=cx + half,
            y1=cy + half,
            terminal=terminal,
        )
        self.vias.append(v)
        return v

    def rects_on_layer(self, layer_idx: int) -> list[Rect]:
        return [r for r in self.rects if r.layer_idx == layer_idx]

    @property
    def bbox(self) -> tuple[float, float, float, float]:
        if not self.rects:
            return (0.0, 0.0, 0.0, 0.0)
        x0 = min(r.x0 for r in self.rects)
        y0 = min(r.y0 for r in self.rects)
        x1 = max(r.x1 for r in self.rects)
        y1 = max(r.y1 for r in self.rects)
        return (x0, y0, x1, y1)

    @property
    def footprint_area_um2(self) -> float:
        x0, y0, x1, y1 = self.bbox
        return max(0.0, (x1 - x0) * (y1 - y0))

    @property
    def metal_area_um2(self) -> float:
        return sum(r.area for r in self.rects)

    def to_voxels(self, pitch_um: float, pad_cells: int = 0) -> tuple[np.ndarray, tuple[float, float]]:
        """Rasterize layout onto a 3D integer grid G[z, y, x] in {0: empty, 1: +, -1: -, 2: shield}.

        Returns (grid, (origin_x, origin_y)).
        """
        x0, y0, x1, y1 = self.bbox
        origin_x = x0 - pad_cells * pitch_um
        origin_y = y0 - pad_cells * pitch_um
        nx = max(1, int(np.ceil((x1 - origin_x) / pitch_um)) + pad_cells)
        ny = max(1, int(np.ceil((y1 - origin_y) / pitch_um)) + pad_cells)
        grid = np.zeros((self.num_layers, ny, nx), dtype=np.int8)
        code_map = {"+": 1, "-": -1, "shield": 2}
        for r in self.rects:
            ix0 = max(0, int(np.floor((r.x0 - origin_x + 1e-9) / pitch_um)))
            ix1 = min(nx, int(np.ceil((r.x1 - origin_x - 1e-9) / pitch_um)))
            iy0 = max(0, int(np.floor((r.y0 - origin_y + 1e-9) / pitch_um)))
            iy1 = min(ny, int(np.ceil((r.y1 - origin_y - 1e-9) / pitch_um)))
            grid[r.layer_idx, iy0:iy1, ix0:ix1] = code_map[r.terminal]
        return grid, (origin_x, origin_y)

    @classmethod
    def from_voxels(
        cls,
        name: str,
        grid: np.ndarray,
        pitch_um: float,
        fill_um: float | None = None,
        origin: tuple[float, float] = (0.0, 0.0),
        add_vias: bool = True,
        via_size_um: float | None = None,
        merge_runs: bool = True,
        metadata: dict[str, object] | None = None,
    ) -> CapacitorLayout:
        """Convert a 3D voxel grid G[z, y, x] in {0, 1 (+), -1 (-), 2 (shield)} to a CapacitorLayout.

        When `fill_um` == `pitch_um` (or None), adjacent same-terminal voxels touch seamlessly
        and can be merged along X (`merge_runs=True`). When `fill_um` < `pitch_um`, each voxel
        becomes an isolated cell of size `fill_um` centered in its `pitch_um` cell.
        """
        if grid.ndim != 3:
            raise ValueError(f"Expected 3D grid (nz, ny, nx), got shape {grid.shape}")
        nz, ny, nx = grid.shape
        fill = pitch_um if fill_um is None else fill_um
        inset = 0.5 * (pitch_um - fill)
        ox, oy = origin
        term_map: dict[int, Terminal] = {1: "+", -1: "-", 2: "shield"}
        layout = cls(name=name, num_layers=nz, metadata=metadata or {})

        for z in range(nz):
            for y in range(ny):
                if merge_runs and abs(inset) < 1e-9:
                    x = 0
                    while x < nx:
                        val = int(grid[z, y, x])
                        if val in term_map:
                            x_end = x + 1
                            while x_end < nx and int(grid[z, y, x_end]) == val:
                                x_end += 1
                            layout.add_rect(
                                z,
                                ox + x * pitch_um,
                                oy + y * pitch_um,
                                ox + x_end * pitch_um,
                                oy + (y + 1) * pitch_um,
                                term_map[val],
                            )
                            x = x_end
                        else:
                            x += 1
                else:
                    for x in range(nx):
                        val = int(grid[z, y, x])
                        if val in term_map:
                            layout.add_rect(
                                z,
                                ox + x * pitch_um + inset,
                                oy + y * pitch_um + inset,
                                ox + (x + 1) * pitch_um - inset,
                                oy + (y + 1) * pitch_um - inset,
                                term_map[val],
                            )

        if add_vias and nz > 1:
            v_size = via_size_um if via_size_um is not None else 0.5 * fill
            for z in range(nz - 1):
                for y in range(ny):
                    for x in range(nx):
                        val = int(grid[z, y, x])
                        if val in term_map and int(grid[z + 1, y, x]) == val:
                            cx = ox + (x + 0.5) * pitch_um
                            cy = oy + (y + 0.5) * pitch_um
                            layout.add_via(z, cx, cy, v_size, term_map[val])

        # Add representative ports on the first + and - rectangles
        for term in ("+", "-"):
            for r in layout.rects:
                if r.terminal == term:
                    layout.ports.append(
                        Port(name=f"P_{term}", terminal=term, layer_idx=r.layer_idx, x=r.cx, y=r.cy)
                    )
                    break

        return layout
