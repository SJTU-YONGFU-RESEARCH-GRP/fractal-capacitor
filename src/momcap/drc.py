"""Fast DRC and terminal connectivity checker for 1-to-3-layer CapacitorLayouts."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

from momcap.geometry.base import CapacitorLayout, Rect, Terminal
from momcap.stackup import StackupConfig


@dataclass
class DRCViolation:
    rule: str
    message: str
    layer_name: str = ""


@dataclass
class DRCReport:
    passed: bool
    violations: list[DRCViolation] = field(default_factory=list)
    plus_components: int = 0
    minus_components: int = 0

    def summary(self) -> str:
        if self.passed:
            return (
                f"DRC PASS (plus_islands={self.plus_components}, "
                f"minus_islands={self.minus_components})"
            )
        lines = [f"DRC FAIL ({len(self.violations)} violations):"]
        for v in self.violations[:10]:
            prefix = f"[{v.layer_name}] " if v.layer_name else ""
            lines.append(f"  - {v.rule}: {prefix}{v.message}")
        if len(self.violations) > 10:
            lines.append(f"  ... and {len(self.violations) - 10} more")
        return "\n".join(lines)


def check_drc(
    layout: CapacitorLayout,
    stackup: StackupConfig,
    require_connected: bool = True,
    tol: float = 1e-6,
) -> DRCReport:
    """Run geometric DRC and 3D terminal connectivity checks on `layout`."""
    violations: list[DRCViolation] = []

    if layout.num_layers > stackup.num_layers:
        violations.append(
            DRCViolation(
                rule="STACKUP_LAYERS",
                message=f"Layout has {layout.num_layers} layers, stackup has {stackup.num_layers}",
            )
        )
        return DRCReport(passed=False, violations=violations)

    # 1. Per-layer metal checks (min width, shorts, min spacing)
    for l_idx in range(layout.num_layers):
        layer = stackup.layers[l_idx]
        rects = layout.rects_on_layer(l_idx)
        for i, r in enumerate(rects):
            if r.min_dim < layer.min_width_um - tol:
                violations.append(
                    DRCViolation(
                        rule="MIN_WIDTH",
                        layer_name=layer.name,
                        message=f"Rect min_dim={r.min_dim:.4f} um < {layer.min_width_um:.4f} um",
                    )
                )
            for j in range(i + 1, len(rects)):
                other = rects[j]
                dist = r.edge_distance(other)
                if r.terminal != other.terminal:
                    if dist == 0.0:
                        violations.append(
                            DRCViolation(
                                rule="SHORT",
                                layer_name=layer.name,
                                message=f"Short between {r.terminal} and {other.terminal}",
                            )
                        )
                    elif dist < layer.min_spacing_um - tol:
                        violations.append(
                            DRCViolation(
                                rule="MIN_SPACING",
                                layer_name=layer.name,
                                message=(
                                    f"Spacing {dist:.4f} um < {layer.min_spacing_um:.4f} um "
                                    f"between {r.terminal} and {other.terminal}"
                                ),
                            )
                        )
                else:
                    # Same terminal: either touching/overlapping (dist == 0) or >= min_spacing
                    if 0.0 < dist < layer.min_spacing_um - tol:
                        violations.append(
                            DRCViolation(
                                rule="SAME_NET_SPACING",
                                layer_name=layer.name,
                                message=(
                                    f"Same-net gap {dist:.4f} um < {layer.min_spacing_um:.4f} um "
                                    f"on {r.terminal}"
                                ),
                            )
                        )

    # 2. Via checks (size, spacing, enclosure on bottom and top metal)
    vias_by_layer: dict[int, list] = {}
    for v in layout.vias:
        vias_by_layer.setdefault(v.lower_idx, []).append(v)

    for lower_idx, via_list in vias_by_layer.items():
        via_rule = stackup.via_between(lower_idx)
        if via_rule is None:
            violations.append(
                DRCViolation(
                    rule="VIA_LAYER_MISSING",
                    message=f"Via placed between layer {lower_idx} and {lower_idx + 1}, but no ViaLayer in stackup",
                )
            )
            continue
        bot_rects = [r for r in layout.rects_on_layer(lower_idx) if r.terminal]
        top_rects = [r for r in layout.rects_on_layer(lower_idx + 1) if r.terminal]

        for i, v in enumerate(via_list):
            if min(v.width, v.height) < via_rule.size_um - tol:
                violations.append(
                    DRCViolation(
                        rule="VIA_SIZE",
                        layer_name=via_rule.name,
                        message=f"Via size {min(v.width, v.height):.4f} um < {via_rule.size_um:.4f} um",
                    )
                )
            enc = via_rule.min_enclosure_um - tol
            v_req = Rect(
                layer_idx=lower_idx,
                x0=v.x0 - enc,
                y0=v.y0 - enc,
                x1=v.x1 + enc,
                y1=v.y1 + enc,
                terminal=v.terminal,
            )
            bot_ok = any(r.terminal == v.terminal and r.contains_rect(v_req, tol=tol) for r in bot_rects)
            top_ok = any(r.terminal == v.terminal and r.contains_rect(v_req, tol=tol) for r in top_rects)
            if not bot_ok:
                violations.append(
                    DRCViolation(
                        rule="VIA_ENCLOSURE_BOT",
                        layer_name=via_rule.name,
                        message=f"Bottom metal ({via_rule.bottom_layer}) does not enclose via by {via_rule.min_enclosure_um:.4f} um",
                    )
                )
            if not top_ok:
                violations.append(
                    DRCViolation(
                        rule="VIA_ENCLOSURE_TOP",
                        layer_name=via_rule.name,
                        message=f"Top metal ({via_rule.top_layer}) does not enclose via by {via_rule.min_enclosure_um:.4f} um",
                    )
                )
            for j in range(i + 1, len(via_list)):
                other_v = via_list[j]
                dist = v.as_rect.edge_distance(other_v.as_rect)
                if dist < via_rule.min_spacing_um - tol:
                    violations.append(
                        DRCViolation(
                            rule="VIA_SPACING",
                            layer_name=via_rule.name,
                            message=f"Via spacing {dist:.4f} um < {via_rule.min_spacing_um:.4f} um",
                        )
                    )

    # 3. 3D Connectivity check per terminal
    plus_islands = _count_connected_components(layout, "+", tol=tol)
    minus_islands = _count_connected_components(layout, "-", tol=tol)
    if require_connected:
        if plus_islands == 0:
            violations.append(DRCViolation(rule="MISSING_TERMINAL", message="No '+' metal present"))
        elif plus_islands > 1:
            violations.append(
                DRCViolation(
                    rule="FLOATING_ISLAND",
                    message=f"'+' terminal has {plus_islands} disconnected components",
                )
            )
        if minus_islands == 0:
            violations.append(DRCViolation(rule="MISSING_TERMINAL", message="No '-' metal present"))
        elif minus_islands > 1:
            violations.append(
                DRCViolation(
                    rule="FLOATING_ISLAND",
                    message=f"'-' terminal has {minus_islands} disconnected components",
                )
            )
        if any(r.terminal == "shield" for r in layout.rects):
            shield_islands = _count_connected_components(layout, "shield", tol=tol)
            if shield_islands > 1:
                violations.append(
                    DRCViolation(
                        rule="FLOATING_ISLAND",
                        message=f"'shield' terminal has {shield_islands} disconnected components",
                    )
                )

    # 4. Port placement validation (when ports are declared)
    for port in layout.ports:
        if not (0 <= port.layer_idx < layout.num_layers):
            violations.append(
                DRCViolation(
                    rule="PORT_LAYER",
                    message=f"Port '{port.name}' layer_idx {port.layer_idx} out of bounds [0, {layout.num_layers - 1}]",
                )
            )
            continue
        on_metal = any(
            r.terminal == port.terminal
            and (r.x0 - tol) <= port.x <= (r.x1 + tol)
            and (r.y0 - tol) <= port.y <= (r.y1 + tol)
            for r in layout.rects_on_layer(port.layer_idx)
        )
        if not on_metal:
            violations.append(
                DRCViolation(
                    rule="PORT_FLOATING",
                    layer_name=stackup.layers[port.layer_idx].name,
                    message=f"Port '{port.name}' ({port.terminal}) at ({port.x:.3f}, {port.y:.3f}) does not lie on matching metal",
                )
            )

    return DRCReport(
        passed=len(violations) == 0,
        violations=violations,
        plus_components=plus_islands,
        minus_components=minus_islands,
    )


def _count_connected_components(layout: CapacitorLayout, terminal: Terminal, tol: float = 1e-6) -> int:
    """Count 3D connected components for a given terminal across metal layers and vias."""
    rects = [(idx, r) for idx, r in enumerate(layout.rects) if r.terminal == terminal]
    if not rects:
        return 0

    n = len(rects)
    adj: list[list[int]] = [[] for _ in range(n)]

    # Same-layer touching/overlapping
    by_layer: dict[int, list[int]] = {}
    for local_idx, (_, r) in enumerate(rects):
        by_layer.setdefault(r.layer_idx, []).append(local_idx)

    for layer_indices in by_layer.values():
        for i in range(len(layer_indices)):
            a = layer_indices[i]
            ra = rects[a][1]
            for j in range(i + 1, len(layer_indices)):
                b = layer_indices[j]
                rb = rects[b][1]
                if ra.touches_or_overlaps(rb, tol=tol):
                    adj[a].append(b)
                    adj[b].append(a)

    # Inter-layer via connections
    for v in layout.vias:
        if v.terminal != terminal:
            continue
        vr = v.as_rect
        bot_hits = [a for a in by_layer.get(v.lower_idx, []) if rects[a][1].overlaps(vr, tol=tol)]
        top_hits = [b for b in by_layer.get(v.lower_idx + 1, []) if rects[b][1].overlaps(vr, tol=tol)]
        for a in bot_hits:
            for b in top_hits:
                adj[a].append(b)
                adj[b].append(a)

    visited = [False] * n
    components = 0
    for start in range(n):
        if visited[start]:
            continue
        components += 1
        q = deque([start])
        visited[start] = True
        while q:
            cur = q.popleft()
            for nxt in adj[cur]:
                if not visited[nxt]:
                    visited[nxt] = True
                    q.append(nxt)
    return components
