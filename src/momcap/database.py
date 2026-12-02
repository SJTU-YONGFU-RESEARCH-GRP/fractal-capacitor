"""Cumulative topology database, structural novelty metric, and 3D Pareto hypervolume."""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from momcap.drc import DRCReport
from momcap.geometry.base import CapacitorLayout
from momcap.surrogate import SurrogateResult


def compute_topology_signature(layout: CapacitorLayout, surr: SurrogateResult) -> list[float]:
    """Compute a normalized 7D physics + geometry signature for structural novelty.

    Dimensions:
      0: C_lat / C_total
      1: C_area / C_total
      2: C_fringe / C_total
      3: Fraction of vias inside the inner 80% bounding box (core vs. perimeter rail)
      4: Normalized Shannon entropy of rectangle orientations (H / V / square)
      5: Bounding-box aspect symmetry (1 - |W - H| / max(W, H))
      6: Normalized log10(Q @ 5 GHz) / 6.0
    """
    x0, y0, x1, y1 = layout.bbox
    w_box = max(x1 - x0, 1e-9)
    h_box = max(y1 - y0, 1e-9)

    # Core-via fraction (inner 80% of bbox)
    if layout.vias:
        ix0, ix1 = x0 + 0.1 * w_box, x1 - 0.1 * w_box
        iy0, iy1 = y0 + 0.1 * h_box, y1 - 0.1 * h_box
        core_vias = sum(1 for v in layout.vias if ix0 <= 0.5 * (v.x0 + v.x1) <= ix1 and iy0 <= 0.5 * (v.y0 + v.y1) <= iy1)
        core_via_frac = core_vias / len(layout.vias)
    else:
        core_via_frac = 0.0

    # Orientation entropy across horizontal / vertical / square rectangles
    n_h = n_v = n_sq = 0
    for r in layout.rects:
        rw, rh = r.width, r.height
        if abs(rw - rh) <= 1e-6:
            n_sq += 1
        elif rw > rh:
            n_h += 1
        else:
            n_v += 1
    tot_r = max(1, n_h + n_v + n_sq)
    entropy = 0.0
    for cnt in (n_h, n_v, n_sq):
        if cnt > 0:
            p = cnt / tot_r
            entropy -= p * math.log(p)
    orient_entropy = entropy / math.log(3.0)

    aspect_sym = 1.0 - abs(w_box - h_box) / max(w_box, h_box)
    q_norm = min(1.0, math.log10(max(surr.q_factor(5e9), 1.0)) / 6.0)

    return [
        round(surr.lat_frac, 4),
        round(surr.area_frac, 4),
        round(surr.fringe_frac, 4),
        round(core_via_frac, 4),
        round(orient_entropy, 4),
        round(aspect_sym, 4),
        round(q_norm, 4),
    ]


def signature_distance(a: list[float], b: list[float]) -> float:
    """Euclidean distance between two topology signatures."""
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def novelty_score(sig: list[float], db_sigs: list[list[float]]) -> float:
    """Minimum distance from `sig` to any existing signature in `db_sigs`."""
    if not db_sigs:
        return 1.0
    return min(signature_distance(sig, s) for s in db_sigs)


def mean_pairwise_diversity(sigs: list[list[float]]) -> float:
    """Average pairwise Euclidean distance across a set of topology signatures."""
    n = len(sigs)
    if n < 2:
        return 0.0
    total = 0.0
    pairs = 0
    for i in range(n):
        for j in range(i + 1, n):
            total += signature_distance(sigs[i], sigs[j])
            pairs += 1
    return total / max(1, pairs)


def objective_vector(surr: SurrogateResult) -> tuple[float, float, float]:
    """Return normalized 3D maximization vector: (density/L, log10(Q@5GHz), C/Csub)."""
    d_norm = min(1.0, max(0.0, surr.density_per_layer_ff_per_um2 / 0.8))
    q_norm = min(1.0, max(0.0, math.log10(max(surr.q_factor(5e9), 1.0)) / 6.0))
    c_csub = surr.c_total_ff / max(surr.c_sub_ff, 1e-12)
    csub_norm = min(1.0, max(0.0, c_csub / 50.0))
    return (d_norm, q_norm, csub_norm)


def compute_hypervolume_3d(points: list[tuple[float, float, float]]) -> float:
    """Exact 3D hypervolume dominated by `points` in [0, 1]^3 above origin (0, 0, 0)."""
    pts = [(max(0.0, x), max(0.0, y), max(0.0, z)) for x, y, z in points if x > 0 and y > 0 and z > 0]
    if not pts:
        return 0.0
    z_levels = sorted({z for _, _, z in pts})
    hv = 0.0
    z_prev = 0.0
    for z_cur in z_levels:
        dz = z_cur - z_prev
        if dz > 0.0:
            # 2D Pareto staircase area for points with z >= z_cur
            active = sorted(((x, y) for x, y, z in pts if z >= z_cur), key=lambda p: p[0], reverse=True)
            area_2d = 0.0
            max_y = 0.0
            for x, y in active:
                if y > max_y:
                    area_2d += x * (y - max_y)
                    max_y = y
            hv += dz * area_2d
        z_prev = z_cur
    return hv


@dataclass
class DatabaseRecord:
    """One recorded topology evaluation (accepted or rejected) in the cumulative DB."""

    topology: str
    num_layers: int
    drc_passed: bool
    accepted: bool
    reason: str
    density_per_layer: float
    q_5ghz: float
    c_csub_ratio: float
    r_series_ohm: float
    novelty: float
    hv_gain: float
    signature: list[float]
    failure_rules: list[str]
    timestamp: str


class TopologyDatabase:
    """Append-only JSONL cumulative database of evaluated MOM capacitor topologies."""

    def __init__(self, path: str | Path = "outputs/db/catalog.jsonl") -> None:
        self.path = Path(path)
        self.records: list[DatabaseRecord] = []
        if self.path.exists():
            self.load()

    def load(self) -> list[DatabaseRecord]:
        self.records = []
        if not self.path.exists():
            return self.records
        for line in self.path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            self.records.append(DatabaseRecord(**data))
        return self.records

    def append(self, rec: DatabaseRecord) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(asdict(rec)) + "\n")
        self.records.append(rec)

    def evaluate_and_record(
        self,
        layout: CapacitorLayout,
        drc: DRCReport,
        surr: SurrogateResult,
        topology_name: str,
        novelty_threshold: float = 0.12,
        min_density_per_layer: float = 0.5,
        min_hv_gain: float = 1e-4,
        allow_novel_only: bool = False,
        record: bool = True,
    ) -> DatabaseRecord:
        """Evaluate 3D Pareto hypervolume gain above a density floor and optionally persist."""
        sig = compute_topology_signature(layout, surr)
        valid_recs = [r for r in self.records if r.drc_passed and r.accepted]
        nov = novelty_score(sig, [r.signature for r in valid_recs])

        existing_pts = [
            (
                min(1.0, max(0.0, r.density_per_layer / 0.8)),
                min(1.0, max(0.0, math.log10(max(r.q_5ghz, 1.0)) / 6.0)),
                min(1.0, max(0.0, r.c_csub_ratio / 50.0)),
            )
            for r in valid_recs
        ]
        hv_before = compute_hypervolume_3d(existing_pts)
        cand_pt = objective_vector(surr)
        passes_floor = surr.density_per_layer_ff_per_um2 > min_density_per_layer
        hv_after = compute_hypervolume_3d(existing_pts + [cand_pt]) if (drc.passed and passes_floor) else hv_before
        hv_gain = max(0.0, hv_after - hv_before)

        if not drc.passed:
            accepted = False
            reason = "DRC_FAIL"
        elif not passes_floor:
            accepted = False
            reason = "BELOW_DENSITY_FLOOR"
        elif hv_gain >= min_hv_gain:
            accepted = True
            reason = "PARETO_HV_GAIN"
        elif allow_novel_only and nov >= novelty_threshold:
            accepted = True
            reason = "NOVEL_REGIME"
        else:
            accepted = False
            reason = "REDUNDANT_DOMINATED"

        rec = DatabaseRecord(
            topology=topology_name,
            num_layers=layout.num_layers,
            drc_passed=drc.passed,
            accepted=accepted,
            reason=reason,
            density_per_layer=round(surr.density_per_layer_ff_per_um2, 5),
            q_5ghz=round(surr.q_factor(5e9), 2),
            c_csub_ratio=round(surr.c_total_ff / max(surr.c_sub_ff, 1e-12), 3),
            r_series_ohm=round(surr.r_series_ohm, 5),
            novelty=round(nov, 4),
            hv_gain=round(hv_gain, 6),
            signature=sig,
            failure_rules=[v.rule for v in drc.violations[:10]],
            timestamp=datetime.now(timezone.utc).isoformat(),
        )
        if record:
            self.append(rec)
        return rec

    def summary(self) -> dict[str, Any]:
        valid = [r for r in self.records if r.drc_passed and r.accepted]
        pts = [
            (
                min(1.0, max(0.0, r.density_per_layer / 0.8)),
                min(1.0, max(0.0, math.log10(max(r.q_5ghz, 1.0)) / 6.0)),
                min(1.0, max(0.0, r.c_csub_ratio / 50.0)),
            )
            for r in valid
        ]
        return {
            "total_records": len(self.records),
            "accepted_count": len(valid),
            "drc_fail_count": sum(1 for r in self.records if not r.drc_passed),
            "hypervolume_3d": round(compute_hypervolume_3d(pts), 6),
            "mean_diversity": round(mean_pairwise_diversity([r.signature for r in valid]), 4),
        }
