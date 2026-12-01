"""Stackup and DRC configuration for 1-to-3-layer MOM capacitors.

All geometric dimensions are in micrometers (um).
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class MetalLayer:
    """Physical and DRC parameters for a single BEOL metal layer."""

    name: str
    z_bottom_um: float
    thickness_um: float
    min_width_um: float
    min_spacing_um: float
    eps_r: float = 3.9
    rho_ohm_m: float = 2.2e-8
    gds_layer: int = 1
    gds_datatype: int = 0

    @property
    def z_top_um(self) -> float:
        return self.z_bottom_um + self.thickness_um

    @property
    def sheet_resistance_ohm_sq(self) -> float:
        """Approximate DC sheet resistance R_sq = rho / t."""
        t_m = self.thickness_um * 1e-6
        return self.rho_ohm_m / t_m

    @property
    def min_pitch_um(self) -> float:
        return self.min_width_um + self.min_spacing_um


@dataclass(frozen=True)
class ViaLayer:
    """Physical and DRC parameters for a via layer connecting two adjacent metals."""

    name: str
    bottom_layer: str
    top_layer: str
    size_um: float
    min_spacing_um: float
    min_enclosure_um: float
    resistance_ohm: float = 1.0
    gds_layer: int = 10
    gds_datatype: int = 0


@dataclass
class StackupConfig:
    """1-to-3-layer BEOL stackup configuration."""

    name: str
    layers: list[MetalLayer]
    vias: list[ViaLayer] = field(default_factory=list)
    eps_r_ild: float = 3.9
    eps_r_passivation: float = 3.9
    substrate_eps_r: float = 11.7
    description: str = ""

    def __post_init__(self) -> None:
        if not (1 <= len(self.layers) <= 3):
            raise ValueError(f"StackupConfig supports 1 to 3 metal layers, got {len(self.layers)}")
        names = [layer.name for layer in self.layers]
        if len(set(names)) != len(names):
            raise ValueError(f"Duplicate metal layer names: {names}")
        # Ensure layers are ordered bottom-to-top by z_bottom_um
        z_vals = [layer.z_bottom_um for layer in self.layers]
        if z_vals != sorted(z_vals):
            raise ValueError("Metal layers must be ordered from bottom to top by z_bottom_um")
        layer_set = set(names)
        for via in self.vias:
            if via.bottom_layer not in layer_set or via.top_layer not in layer_set:
                raise ValueError(
                    f"Via '{via.name}' references unknown layer(s): "
                    f"{via.bottom_layer} -> {via.top_layer}"
                )

    @property
    def num_layers(self) -> int:
        return len(self.layers)

    def layer_index(self, name: str) -> int:
        for idx, layer in enumerate(self.layers):
            if layer.name == name:
                return idx
        raise KeyError(f"Unknown metal layer: {name}")

    def ild_thickness_um(self, lower_idx: int) -> float:
        """Vertical oxide thickness between layer[lower_idx] and layer[lower_idx + 1]."""
        if lower_idx < 0 or lower_idx >= len(self.layers) - 1:
            raise IndexError(f"Invalid lower layer index {lower_idx} for {len(self.layers)} layers")
        gap = self.layers[lower_idx + 1].z_bottom_um - self.layers[lower_idx].z_top_um
        if gap <= 0:
            raise ValueError(
                f"Non-positive ILD thickness ({gap} um) between "
                f"{self.layers[lower_idx].name} and {self.layers[lower_idx + 1].name}"
            )
        return gap

    def via_between(self, lower_idx: int) -> ViaLayer | None:
        """Return the ViaLayer connecting layer[lower_idx] and layer[lower_idx + 1], if any."""
        if lower_idx < 0 or lower_idx >= len(self.layers) - 1:
            return None
        b_name = self.layers[lower_idx].name
        t_name = self.layers[lower_idx + 1].name
        for via in self.vias:
            if via.bottom_layer == b_name and via.top_layer == t_name:
                return via
        return None

    def slice_layers(self, num_layers: int) -> StackupConfig:
        """Return a new StackupConfig restricted to the bottom `num_layers` (1..3)."""
        if not (1 <= num_layers <= len(self.layers)):
            raise ValueError(f"Cannot slice {num_layers} layers from {len(self.layers)}-layer stackup")
        kept_layers = list(self.layers[:num_layers])
        kept_names = {layer.name for layer in kept_layers}
        kept_vias = [
            via for via in self.vias if via.bottom_layer in kept_names and via.top_layer in kept_names
        ]
        return StackupConfig(
            name=f"{self.name}_{num_layers}L",
            layers=kept_layers,
            vias=kept_vias,
            eps_r_ild=self.eps_r_ild,
            eps_r_passivation=self.eps_r_passivation,
            substrate_eps_r=self.substrate_eps_r,
            description=self.description,
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> StackupConfig:
        layers = [MetalLayer(**item) for item in data["layers"]]
        vias = [ViaLayer(**item) for item in data.get("vias", [])]
        return cls(
            name=data["name"],
            layers=layers,
            vias=vias,
            eps_r_ild=float(data.get("eps_r_ild", 3.9)),
            eps_r_passivation=float(data.get("eps_r_passivation", 3.9)),
            substrate_eps_r=float(data.get("substrate_eps_r", 11.7)),
            description=data.get("description", ""),
        )

    def to_file(self, path: str | Path) -> None:
        out_path = Path(path)
        payload = self.to_dict()
        if out_path.suffix.lower() == ".json":
            out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        else:
            out_path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")

    @classmethod
    def from_file(cls, path: str | Path) -> StackupConfig:
        in_path = Path(path)
        text = in_path.read_text(encoding="utf-8")
        if in_path.suffix.lower() == ".json":
            data = json.loads(text)
        else:
            data = yaml.safe_load(text)
        return cls.from_dict(data)


def _freepdk45_m1_m3() -> StackupConfig:
    """FreePDK45 M1-M3 preset (45nm predictive PDK, low-k BEOL)."""
    return StackupConfig(
        name="freepdk45_m1_m3",
        description="FreePDK45 Metal1-Metal3 stackup (low-k ILD eps_r=2.5, Cu BEOL)",
        eps_r_ild=2.5,
        eps_r_passivation=3.9,
        layers=[
            MetalLayer(
                name="M1",
                z_bottom_um=0.40,
                thickness_um=0.13,
                min_width_um=0.065,
                min_spacing_um=0.065,
                eps_r=2.5,
                rho_ohm_m=2.5e-8,
                gds_layer=11,
                gds_datatype=0,
            ),
            MetalLayer(
                name="M2",
                z_bottom_um=0.65,
                thickness_um=0.14,
                min_width_um=0.070,
                min_spacing_um=0.070,
                eps_r=2.5,
                rho_ohm_m=2.4e-8,
                gds_layer=13,
                gds_datatype=0,
            ),
            MetalLayer(
                name="M3",
                z_bottom_um=0.91,
                thickness_um=0.14,
                min_width_um=0.070,
                min_spacing_um=0.070,
                eps_r=2.5,
                rho_ohm_m=2.4e-8,
                gds_layer=15,
                gds_datatype=0,
            ),
        ],
        vias=[
            ViaLayer(
                name="VIA1",
                bottom_layer="M1",
                top_layer="M2",
                size_um=0.065,
                min_spacing_um=0.075,
                min_enclosure_um=0.015,
                resistance_ohm=2.5,
                gds_layer=12,
                gds_datatype=0,
            ),
            ViaLayer(
                name="VIA2",
                bottom_layer="M2",
                top_layer="M3",
                size_um=0.070,
                min_spacing_um=0.080,
                min_enclosure_um=0.015,
                resistance_ohm=2.2,
                gds_layer=14,
                gds_datatype=0,
            ),
        ],
    )


def _freepdk45_m2_m4() -> StackupConfig:
    """FreePDK45 M2-M4 preset (reduced substrate parasitic C_sub)."""
    return StackupConfig(
        name="freepdk45_m2_m4",
        description="FreePDK45 Metal2-Metal4 stackup (elevated above substrate)",
        eps_r_ild=2.5,
        eps_r_passivation=3.9,
        layers=[
            MetalLayer(
                name="M2",
                z_bottom_um=0.65,
                thickness_um=0.14,
                min_width_um=0.070,
                min_spacing_um=0.070,
                eps_r=2.5,
                rho_ohm_m=2.4e-8,
                gds_layer=13,
                gds_datatype=0,
            ),
            MetalLayer(
                name="M3",
                z_bottom_um=0.91,
                thickness_um=0.14,
                min_width_um=0.070,
                min_spacing_um=0.070,
                eps_r=2.5,
                rho_ohm_m=2.4e-8,
                gds_layer=15,
                gds_datatype=0,
            ),
            MetalLayer(
                name="M4",
                z_bottom_um=1.20,
                thickness_um=0.28,
                min_width_um=0.140,
                min_spacing_um=0.140,
                eps_r=2.5,
                rho_ohm_m=2.2e-8,
                gds_layer=17,
                gds_datatype=0,
            ),
        ],
        vias=[
            ViaLayer(
                name="VIA2",
                bottom_layer="M2",
                top_layer="M3",
                size_um=0.070,
                min_spacing_um=0.080,
                min_enclosure_um=0.015,
                resistance_ohm=2.2,
                gds_layer=14,
                gds_datatype=0,
            ),
            ViaLayer(
                name="VIA3",
                bottom_layer="M3",
                top_layer="M4",
                size_um=0.070,
                min_spacing_um=0.080,
                min_enclosure_um=0.020,
                resistance_ohm=1.5,
                gds_layer=16,
                gds_datatype=0,
            ),
        ],
    )


def _generic_3layer() -> StackupConfig:
    """Symmetric 3-layer 100nm-class generic CMOS BEOL stackup for clean scaling studies."""
    return StackupConfig(
        name="generic_3layer",
        description="Symmetric 3-layer generic BEOL stackup (w_min=0.1 um, s_min=0.1 um, SiO2)",
        eps_r_ild=3.9,
        eps_r_passivation=3.9,
        layers=[
            MetalLayer(
                name="M1",
                z_bottom_um=0.50,
                thickness_um=0.20,
                min_width_um=0.10,
                min_spacing_um=0.10,
                eps_r=3.9,
                rho_ohm_m=2.2e-8,
                gds_layer=1,
                gds_datatype=0,
            ),
            MetalLayer(
                name="M2",
                z_bottom_um=0.90,
                thickness_um=0.20,
                min_width_um=0.10,
                min_spacing_um=0.10,
                eps_r=3.9,
                rho_ohm_m=2.2e-8,
                gds_layer=2,
                gds_datatype=0,
            ),
            MetalLayer(
                name="M3",
                z_bottom_um=1.30,
                thickness_um=0.20,
                min_width_um=0.10,
                min_spacing_um=0.10,
                eps_r=3.9,
                rho_ohm_m=2.2e-8,
                gds_layer=3,
                gds_datatype=0,
            ),
        ],
        vias=[
            ViaLayer(
                name="V12",
                bottom_layer="M1",
                top_layer="M2",
                size_um=0.10,
                min_spacing_um=0.10,
                min_enclosure_um=0.02,
                resistance_ohm=1.0,
                gds_layer=11,
                gds_datatype=0,
            ),
            ViaLayer(
                name="V23",
                bottom_layer="M2",
                top_layer="M3",
                size_um=0.10,
                min_spacing_um=0.10,
                min_enclosure_um=0.02,
                resistance_ohm=1.0,
                gds_layer=12,
                gds_datatype=0,
            ),
        ],
    )


STACKUP_PRESETS = {
    "freepdk45_m1_m3": _freepdk45_m1_m3,
    "freepdk45_m2_m4": _freepdk45_m2_m4,
    "generic_3layer": _generic_3layer,
}


def get_stackup_preset(name: str, num_layers: int | None = None) -> StackupConfig:
    """Return a preset StackupConfig, optionally sliced to 1, 2, or 3 layers."""
    if name not in STACKUP_PRESETS:
        available = ", ".join(sorted(STACKUP_PRESETS))
        raise KeyError(f"Unknown stackup preset '{name}'. Available: {available}")
    cfg = STACKUP_PRESETS[name]()
    if num_layers is not None:
        cfg = cfg.slice_layers(num_layers)
    return cfg
