"""DeviceCAD quasi-static 3D capacitance matrix adapter and layer-ablation runner."""

from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from momcap.export_gds import export_gds
from momcap.geometry.base import CapacitorLayout
from momcap.stackup import StackupConfig


def is_devicecad_available(cli_cmd: str = "devicecad") -> bool:
    """Return True if the DeviceCAD CLI executable is on PATH."""
    return shutil.which(cli_cmd) is not None


@dataclass
class DeviceCADConfig:
    """Configuration for DeviceCAD quasi-static 3D extraction."""

    cli_cmd: str = "devicecad"
    ablate_layers: bool = False
    units: str = "um"


@dataclass
class DeviceCADResult:
    """Extracted 2-terminal capacitance matrix and differential/parasitic decomposition."""

    config_path: Path
    gds_path: Path
    executed: bool
    c11_ff: float | None = None
    c12_ff: float | None = None
    c22_ff: float | None = None

    @property
    def c_diff_ff(self) -> float | None:
        if self.c12_ff is None:
            return None
        return -self.c12_ff

    @property
    def c_sub_plus_ff(self) -> float | None:
        if self.c11_ff is None or self.c12_ff is None:
            return None
        return self.c11_ff + self.c12_ff

    @property
    def c_sub_minus_ff(self) -> float | None:
        if self.c22_ff is None or self.c12_ff is None:
            return None
        return self.c22_ff + self.c12_ff


def parse_devicecad_cap_matrix(payload: dict[str, Any]) -> tuple[float, float, float]:
    """Parse a 2x2 Maxwell capacitance matrix (in fF) from DeviceCAD JSON output.

    Supports either {"C11": ..., "C12": ..., "C22": ...} or {"matrix_ff": [[c11, c12], [c21, c22]]}.
    """
    if "matrix_ff" in payload:
        mat = payload["matrix_ff"]
        return float(mat[0][0]), float(mat[0][1]), float(mat[1][1])
    return float(payload["C11"]), float(payload["C12"]), float(payload["C22"])


def prepare_devicecad_job(
    layout: CapacitorLayout,
    stackup: StackupConfig,
    work_dir: str | Path,
    cfg: DeviceCADConfig | None = None,
) -> tuple[Path, Path]:
    """Export GDSII and DeviceCAD JSON job spec (with optional layer-ablation sub-jobs)."""
    cfg = cfg or DeviceCADConfig()
    out_dir = Path(work_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    gds_path = export_gds(layout, stackup, out_dir / f"{layout.name}.gds")
    ablation_jobs: list[dict[str, Any]] = []
    if cfg.ablate_layers and layout.num_layers > 1:
        for active_layer in range(layout.num_layers):
            ablation_jobs.append(
                {
                    "name": f"{layout.name}_only_{stackup.layers[active_layer].name}",
                    "active_layers": [stackup.layers[active_layer].name],
                    "purpose": "Isolate single-layer C_lat + C_fringe",
                }
            )

    job_spec = {
        "design_name": layout.name,
        "gds_file": gds_path.name,
        "units": cfg.units,
        "terminals": {
            "P_plus": [
                {"layer": stackup.layers[p.layer_idx].name, "x": p.x, "y": p.y}
                for p in layout.ports
                if p.terminal == "+"
            ],
            "P_minus": [
                {"layer": stackup.layers[p.layer_idx].name, "x": p.x, "y": p.y}
                for p in layout.ports
                if p.terminal == "-"
            ],
        },
        "stackup": stackup.to_dict(),
        "ablation_jobs": ablation_jobs,
    }
    cfg_path = out_dir / "devicecad_job.json"
    cfg_path.write_text(json.dumps(job_spec, indent=2), encoding="utf-8")
    return cfg_path, gds_path


def run_devicecad(
    layout: CapacitorLayout,
    stackup: StackupConfig,
    work_dir: str | Path,
    cfg: DeviceCADConfig | None = None,
    dry_run: bool = False,
) -> DeviceCADResult:
    """Prepare and optionally invoke DeviceCAD for quasi-static 3D capacitance extraction."""
    cfg = cfg or DeviceCADConfig()
    out_dir = Path(work_dir)
    cfg_path, gds_path = prepare_devicecad_job(layout, stackup, out_dir, cfg=cfg)

    if dry_run:
        return DeviceCADResult(config_path=cfg_path, gds_path=gds_path, executed=False)

    if not is_devicecad_available(cfg.cli_cmd):
        raise RuntimeError(
            f"DeviceCAD executable '{cfg.cli_cmd}' not found on PATH. "
            f"Prepared job files at {cfg_path} and {gds_path} (use dry_run=True to skip execution)."
        )

    out_json = out_dir / "devicecad_result.json"
    subprocess.run(
        [cfg.cli_cmd, "--config", str(cfg_path), "--output", str(out_json)],
        check=True,
        cwd=str(out_dir),
    )
    payload = json.loads(out_json.read_text(encoding="utf-8"))
    c11, c12, c22 = parse_devicecad_cap_matrix(payload)
    return DeviceCADResult(
        config_path=cfg_path,
        gds_path=gds_path,
        executed=True,
        c11_ff=c11,
        c12_ff=c12,
        c22_ff=c22,
    )
