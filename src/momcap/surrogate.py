"""Fast analytical/semi-empirical capacitance & parasitic surrogate for 1-3L MOM capacitors."""

from __future__ import annotations

import math
from dataclasses import dataclass

from momcap.geometry.base import CapacitorLayout, Rect
from momcap.stackup import StackupConfig

# Vacuum permittivity in fF / um: 8.854187817e-12 F/m * 1e15 fF/F * 1e-6 m/um
EPS0_FF_PER_UM = 8.854187817e-3


@dataclass
class SurrogateResult:
    """Decomposed capacitance and parasitic estimates from the analytical surrogate."""

    c_lat_ff: float
    c_area_ff: float
    c_fringe_ff: float
    c_total_ff: float
    c_sub_ff: float
    r_series_ohm: float
    footprint_area_um2: float
    density_ff_per_um2: float
    num_layers: int = 1

    @property
    def density_per_layer_ff_per_um2(self) -> float:
        return self.density_ff_per_um2 / max(1, self.num_layers)

    @property
    def lat_frac(self) -> float:
        return self.c_lat_ff / self.c_total_ff if self.c_total_ff > 0 else 0.0

    @property
    def area_frac(self) -> float:
        return self.c_area_ff / self.c_total_ff if self.c_total_ff > 0 else 0.0

    @property
    def fringe_frac(self) -> float:
        return self.c_fringe_ff / self.c_total_ff if self.c_total_ff > 0 else 0.0

    def q_factor(self, freq_hz: float = 5e9) -> float:
        """Estimated series-RC quality factor Q = 1 / (2 * pi * f * C * R_s)."""
        c_f = self.c_total_ff * 1e-15
        denom = 2.0 * math.pi * freq_hz * c_f * max(self.r_series_ohm, 1e-6)
        return 1.0 / denom if denom > 0 else 0.0


def _facing_overlap_and_gap(a: Rect, b: Rect) -> tuple[float, float, float]:
    """Return (facing_length, normal_gap, corner_diag_dist) between two same-layer rects."""
    ov_x = min(a.x1, b.x1) - max(a.x0, b.x0)
    ov_y = min(a.y1, b.y1) - max(a.y0, b.y0)
    gx = max(0.0, max(a.x0 - b.x1, b.x0 - a.x1))
    gy = max(0.0, max(a.y0 - b.y1, b.y0 - a.y1))
    if ov_y > 0.0 and gx > 0.0:
        return ov_y, gx, 0.0
    if ov_x > 0.0 and gy > 0.0:
        return ov_x, gy, 0.0
    if gx > 0.0 and gy > 0.0:
        return 0.0, 0.0, math.hypot(gx, gy)
    return 0.0, 0.0, 0.0


def evaluate_surrogate(layout: CapacitorLayout, stackup: StackupConfig) -> SurrogateResult:
    """Estimate C_lat, C_area, C_fringe, C_sub, and R_s for a 1-to-3-layer CapacitorLayout."""
    c_lat = 0.0
    c_area = 0.0
    c_fringe = 0.0

    # 1. Same-layer lateral (C_lat) + same-layer top/bottom surface fringing (C_fringe)
    for k in range(layout.num_layers):
        layer = stackup.layers[k]
        eps = layer.eps_r
        t = layer.thickness_um
        plus_rects = [r for r in layout.rects_on_layer(k) if r.terminal == "+"]
        minus_rects = [r for r in layout.rects_on_layer(k) if r.terminal == "-"]

        # Cutoff for lateral interaction so distant rectangles don't dominate O(N^2)
        cutoff = 8.0 * max(layer.min_spacing_um, t)
        plus_sorted = sorted(plus_rects, key=lambda r: r.x0)
        minus_sorted = sorted(minus_rects, key=lambda r: r.x0)
        j_start = 0
        for rp in plus_sorted:
            while j_start < len(minus_sorted) and minus_sorted[j_start].x1 < rp.x0 - cutoff:
                j_start += 1
            for j in range(j_start, len(minus_sorted)):
                rm = minus_sorted[j]
                if rm.x0 > rp.x1 + cutoff:
                    break
                length, gap, diag = _facing_overlap_and_gap(rp, rm)
                if length > 0.0 and gap <= cutoff:
                    # Direct parallel-plate sidewall capacitance
                    c_lat += EPS0_FF_PER_UM * eps * (length * t / gap)
                    # Top/bottom coplanar fringing along the facing edge (Yuan-Trick / Sakurai-like)
                    w_eff = min(rp.min_dim, rm.min_dim)
                    fringe_factor = (2.0 / math.pi) * math.log1p(2.0 * w_eff / (gap + 0.5 * t))
                    c_fringe += 0.5 * EPS0_FF_PER_UM * eps * length * fringe_factor
                elif diag > 0.0 and diag <= 3.0 * layer.min_spacing_um:
                    # Corner-to-corner diagonal fringing
                    c_fringe += 0.25 * EPS0_FF_PER_UM * eps * (t / (1.0 + diag / layer.min_spacing_um))

    # 2. Inter-layer vertical overlap (C_area) and diagonal edge fringing (C_fringe)
    for k in range(layout.num_layers - 1):
        h_ild = stackup.ild_thickness_um(k)
        eps_ild = stackup.eps_r_ild
        lower_rects = sorted((r for r in layout.rects_on_layer(k) if r.terminal in ("+", "-")), key=lambda r: r.x0)
        upper_rects = sorted((r for r in layout.rects_on_layer(k + 1) if r.terminal in ("+", "-")), key=lambda r: r.x0)

        cutoff_diag = 5.0 * h_ild
        j_start = 0
        for rl in lower_rects:
            while j_start < len(upper_rects) and upper_rects[j_start].x1 < rl.x0 - cutoff_diag:
                j_start += 1
            for j in range(j_start, len(upper_rects)):
                ru = upper_rects[j]
                if ru.x0 > rl.x1 + cutoff_diag:
                    break
                if rl.terminal == ru.terminal:
                    continue
                ov_area = rl.overlap_area(ru)
                if ov_area > 0.0:
                    c_area += EPS0_FF_PER_UM * eps_ild * (ov_area / h_ild)
                else:
                    # Non-overlapping opposite-polarity inter-layer diagonal fringing
                    ov_x = min(rl.x1, ru.x1) - max(rl.x0, ru.x0)
                    ov_y = min(rl.y1, ru.y1) - max(rl.y0, ru.y0)
                    gx = max(0.0, max(rl.x0 - ru.x1, ru.x0 - rl.x1))
                    gy = max(0.0, max(rl.y0 - ru.y1, ru.y0 - rl.y1))
                    if ov_y > 0.0 and 0.0 < gx <= cutoff_diag:
                        d_eff = math.hypot(gx, h_ild)
                        c_fringe += (
                            EPS0_FF_PER_UM
                            * eps_ild
                            * ov_y
                            * (0.35 / math.pi)
                            * math.log1p(2.0 * h_ild / d_eff)
                        )
                    elif ov_x > 0.0 and 0.0 < gy <= cutoff_diag:
                        d_eff = math.hypot(gy, h_ild)
                        c_fringe += (
                            EPS0_FF_PER_UM
                            * eps_ild
                            * ov_x
                            * (0.35 / math.pi)
                            * math.log1p(2.0 * h_ild / d_eff)
                        )

    # 2b. Inter-layer via-to-via lateral & fringing capacitance through the ILD
    for k in range(layout.num_layers - 1):
        via_rule = stackup.via_between(k)
        if via_rule is None:
            continue
        h_ild = stackup.ild_thickness_um(k)
        eps_ild = stackup.eps_r_ild
        plus_vias = sorted((v.as_rect for v in layout.vias if v.lower_idx == k and v.terminal == "+"), key=lambda r: r.x0)
        minus_vias = sorted((v.as_rect for v in layout.vias if v.lower_idx == k and v.terminal == "-"), key=lambda r: r.x0)
        if not plus_vias or not minus_vias:
            continue
        cutoff_v = 8.0 * max(via_rule.min_spacing_um, h_ild)
        j_start = 0
        for vp in plus_vias:
            while j_start < len(minus_vias) and minus_vias[j_start].x1 < vp.x0 - cutoff_v:
                j_start += 1
            for j in range(j_start, len(minus_vias)):
                vm = minus_vias[j]
                if vm.x0 > vp.x1 + cutoff_v:
                    break
                length, gap, diag = _facing_overlap_and_gap(vp, vm)
                if length > 0.0 and gap <= cutoff_v:
                    c_lat += EPS0_FF_PER_UM * eps_ild * (length * h_ild / gap)
                    w_eff = min(vp.min_dim, vm.min_dim)
                    fringe_factor = (2.0 / math.pi) * math.log1p(2.0 * w_eff / (gap + 0.5 * h_ild))
                    c_fringe += 0.5 * EPS0_FF_PER_UM * eps_ild * length * fringe_factor
                elif diag > 0.0 and diag <= 3.0 * via_rule.min_spacing_um:
                    c_fringe += 0.25 * EPS0_FF_PER_UM * eps_ild * (h_ild / (1.0 + diag / via_rule.min_spacing_um))

    # 3. Substrate parasitic capacitance C_sub (sums both '+' and '-' areas;
    #    uses stackup.eps_r_ild and geometry-blind 1/(k+1) lower-layer shielding weight)
    c_sub = 0.0
    for k in range(layout.num_layers):
        layer = stackup.layers[k]
        shield_weight = 1.0 / (k + 1)
        area_k = sum(r.area for r in layout.rects_on_layer(k) if r.terminal in ("+", "-"))
        c_sub += shield_weight * EPS0_FF_PER_UM * stackup.eps_r_ild * (area_k / layer.z_bottom_um)

    # 4. Effective series resistance R_s (lumped branch-parallel heuristic across layers + via R;
    #    omits dielectric tan(delta), substrate loss R_sub, skin/proximity effects, and L_s/SRF)
    inv_r_sum = 0.0
    x0, y0, x1, y1 = layout.bbox
    span = max(x1 - x0, y1 - y0, 0.1)
    for k in range(layout.num_layers):
        rects_k = layout.rects_on_layer(k)
        if not rects_k:
            continue
        r_sq = stackup.layers[k].sheet_resistance_ohm_sq
        avg_w = sum(r.min_dim for r in rects_k) / len(rects_k)
        # Heuristic parallel branch count proportional to primitive rect count
        n_branches = max(1.0, len(rects_k) * 0.25)
        r_layer = r_sq * (span / max(avg_w, 1e-3)) / n_branches
        inv_r_sum += 1.0 / max(r_layer, 1e-6)

    r_metal = 1.0 / inv_r_sum if inv_r_sum > 0 else 10.0
    r_via = 0.0
    if layout.vias:
        for lower_idx in range(layout.num_layers - 1):
            v_rule = stackup.via_between(lower_idx)
            n_v = sum(1 for v in layout.vias if v.lower_idx == lower_idx)
            if v_rule is not None and n_v > 0:
                r_via += v_rule.resistance_ohm / max(1, n_v // 2)
    r_series = r_metal + r_via

    c_total = c_lat + c_area + c_fringe
    fp_area = max(layout.footprint_area_um2, 1e-9)
    return SurrogateResult(
        c_lat_ff=c_lat,
        c_area_ff=c_area,
        c_fringe_ff=c_fringe,
        c_total_ff=c_total,
        c_sub_ff=c_sub,
        r_series_ohm=r_series,
        footprint_area_um2=fp_area,
        density_ff_per_um2=c_total / fp_area,
        num_layers=layout.num_layers,
    )
