"""openEMS / CSXCAD 3D FDTD simulation builder and runner for 1-3L MOM capacitors."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from momcap.geometry.base import CapacitorLayout
from momcap.stackup import StackupConfig


def is_openems_available() -> bool:
    """Return True if both CSXCAD and openEMS Python bindings are importable."""
    return (
        importlib.util.find_spec("CSXCAD") is not None
        and importlib.util.find_spec("openEMS") is not None
    )


@dataclass
class OpenEMSConfig:
    """Configuration for broadband FDTD Y-parameter extraction."""

    f_start_hz: float = 0.5e9
    f_stop_hz: float = 10.0e9
    n_freq: int = 101
    mesh_res_um: float = 0.05
    pad_xy_um: float = 1.0
    pad_z_um: float = 1.0
    port_r_ohm: float = 50.0
    end_criteria: float = 1e-4
    include_substrate: bool = False


@dataclass
class OpenEMSResult:
    """Extracted frequency-dependent capacitance, series resistance, and Q-factor."""

    script_path: Path
    executed: bool
    freqs_hz: list[float] | None = None
    c_eff_ff: list[float] | None = None
    r_series_ohm: list[float] | None = None
    q_factor: list[float] | None = None


def build_openems_script(
    layout: CapacitorLayout,
    stackup: StackupConfig,
    sim_dir: str | Path,
    cfg: OpenEMSConfig | None = None,
) -> Path:
    """Generate a self-contained CSXCAD/openEMS FDTD script (`run_openems.py`) for `layout`."""
    cfg = cfg or OpenEMSConfig()
    out_dir = Path(sim_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    x0, y0, x1, y1 = layout.bbox
    z_max = stackup.layers[layout.num_layers - 1].z_top_um

    # Serialize geometry primitives cleanly for the standalone script
    metal_boxes = []
    for r in layout.rects:
        layer = stackup.layers[r.layer_idx]
        metal_boxes.append(
            {
                "layer": layer.name,
                "terminal": r.terminal,
                "sigma": 1.0 / layer.rho_ohm_m,
                "start": [r.x0, r.y0, layer.z_bottom_um],
                "stop": [r.x1, r.y1, layer.z_top_um],
            }
        )

    via_boxes = []
    for v in layout.vias:
        b_layer = stackup.layers[v.lower_idx]
        t_layer = stackup.layers[v.lower_idx + 1]
        v_rule = stackup.via_between(v.lower_idx)
        sigma = 1.0 / (0.5 * (b_layer.rho_ohm_m + t_layer.rho_ohm_m))
        via_boxes.append(
            {
                "name": v_rule.name if v_rule else f"V{v.lower_idx}",
                "terminal": v.terminal,
                "sigma": sigma,
                "start": [v.x0, v.y0, b_layer.z_top_um],
                "stop": [v.x1, v.y1, t_layer.z_bottom_um],
            }
        )

    p_plus = next((p for p in layout.ports if p.terminal == "+"), None)
    p_minus = next((p for p in layout.ports if p.terminal == "-"), None)
    if p_plus is None or p_minus is None:
        raise ValueError("Layout must define both '+' and '-' ports for openEMS excitation")

    z_p = stackup.layers[p_plus.layer_idx].z_bottom_um
    z_m = stackup.layers[p_minus.layer_idx].z_top_um

    geom_json_path = out_dir / "geometry.json"
    geom_payload = {
        "name": layout.name,
        "bbox": [x0, y0, x1, y1],
        "z_max": z_max,
        "eps_r_ild": stackup.eps_r_ild,
        "substrate_eps_r": stackup.substrate_eps_r,
        "metal_boxes": metal_boxes,
        "via_boxes": via_boxes,
        "port_plus": [p_plus.x, p_plus.y, z_p],
        "port_minus": [p_minus.x, p_minus.y, z_m],
        "config": {
            "f_start_hz": cfg.f_start_hz,
            "f_stop_hz": cfg.f_stop_hz,
            "n_freq": cfg.n_freq,
            "mesh_res_um": cfg.mesh_res_um,
            "pad_xy_um": cfg.pad_xy_um,
            "pad_z_um": cfg.pad_z_um,
            "port_r_ohm": cfg.port_r_ohm,
            "end_criteria": cfg.end_criteria,
            "include_substrate": cfg.include_substrate,
        },
    }
    geom_json_path.write_text(json.dumps(geom_payload, indent=2), encoding="utf-8")

    script = f'''"""Auto-generated openEMS FDTD simulation for {layout.name}."""
import json
from pathlib import Path
import numpy as np
from CSXCAD import ContinuousStructure
from openEMS import openEMS
from openEMS.physical_constants import EPS0

SIM_DIR = Path(__file__).resolve().parent
DATA = json.loads((SIM_DIR / "geometry.json").read_text(encoding="utf-8"))
CFG = DATA["config"]

unit = 1e-6  # micrometers
FDTD = openEMS(EndCriteria=CFG["end_criteria"])
f0 = 0.5 * (CFG["f_start_hz"] + CFG["f_stop_hz"])
fc = 0.5 * (CFG["f_stop_hz"] - CFG["f_start_hz"])
FDTD.SetGaussExcite(f0, fc)
FDTD.SetBoundaryCond(["PML_8"] * 6)

CSX = ContinuousStructure()
FDTD.SetCSX(CSX)
mesh = CSX.GetGrid()
mesh.SetDeltaUnit(unit)

x0, y0, x1, y1 = DATA["bbox"]
pad_xy = CFG["pad_xy_um"]
pad_z = CFG["pad_z_um"]
z_max = DATA["z_max"]

# Dielectric ILD box
ild = CSX.AddMaterial("ILD", epsilon=DATA["eps_r_ild"])
ild.AddBox([x0 - pad_xy, y0 - pad_xy, 0.0], [x1 + pad_xy, y1 + pad_xy, z_max + pad_z], priority=1)

if CFG["include_substrate"]:
    sub = CSX.AddMaterial("Substrate", epsilon=DATA["substrate_eps_r"], kappa=10.0)
    sub.AddBox([x0 - pad_xy, y0 - pad_xy, -pad_z], [x1 + pad_xy, y1 + pad_xy, 0.0], priority=1)

# Metals & vias
metal_mats = {{}}
for idx, box in enumerate(DATA["metal_boxes"]):
    key = (box["layer"], box["sigma"])
    if key not in metal_mats:
        metal_mats[key] = CSX.AddMaterial(f"Metal_{{box['layer']}}", kappa=box["sigma"])
    metal_mats[key].AddBox(box["start"], box["stop"], priority=10)

for idx, vbox in enumerate(DATA["via_boxes"]):
    key = (vbox["name"], vbox["sigma"])
    if key not in metal_mats:
        metal_mats[key] = CSX.AddMaterial(f"Via_{{vbox['name']}}", kappa=vbox["sigma"])
    metal_mats[key].AddBox(vbox["start"], vbox["stop"], priority=10)

# Lumped port between '+' and '-'
pp = DATA["port_plus"]
pm = DATA["port_minus"]
port = FDTD.AddLumpedPort(1, CFG["port_r_ohm"], pp, pm, "z", excite=1.0, priority=20)

# Graded mesh aligned to bounding box
res = CFG["mesh_res_um"]
mesh.AddLine("x", np.linspace(x0, x1, max(11, int(round((x1 - x0) / res)) + 1)))
mesh.AddLine("y", np.linspace(y0, y1, max(11, int(round((y1 - y0) / res)) + 1)))
mesh.AddLine("z", np.linspace(0.0, z_max, max(9, int(round(z_max / res)) + 1)))
mesh.AddLine("x", [x0 - pad_xy, x1 + pad_xy])
mesh.AddLine("y", [y0 - pad_xy, y1 + pad_xy])
mesh.AddLine("z", [-pad_z if CFG["include_substrate"] else 0.0, z_max + pad_z])
mesh.SmoothMeshLines("all", res * 2.0, 1.3)

FDTD.Run(str(SIM_DIR / "fdtd_run"), cleanup=True)

freqs = np.linspace(CFG["f_start_hz"], CFG["f_stop_hz"], CFG["n_freq"])
port.CalcPort(str(SIM_DIR / "fdtd_run"), freqs)
s11 = port.uf_ref / port.uf_inc
z0 = CFG["port_r_ohm"]
zin = z0 * (1.0 + s11) / (1.0 - s11)
y11 = 1.0 / zin
c_eff_ff = (np.imag(y11) / (2.0 * np.pi * freqs)) * 1e15
r_s = np.real(zin)
q_val = -np.imag(zin) / np.maximum(np.real(zin), 1e-12)

out = {{
    "freqs_hz": freqs.tolist(),
    "c_eff_ff": c_eff_ff.tolist(),
    "r_series_ohm": r_s.tolist(),
    "q_factor": q_val.tolist(),
}}
(SIM_DIR / "openems_results.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print("openEMS extraction complete:", SIM_DIR / "openems_results.json")
'''
    script_path = out_dir / "run_openems.py"
    script_path.write_text(script, encoding="utf-8")
    return script_path


def run_openems(
    layout: CapacitorLayout,
    stackup: StackupConfig,
    work_dir: str | Path,
    cfg: OpenEMSConfig | None = None,
    dry_run: bool = False,
) -> OpenEMSResult:
    """Build (and optionally execute) an openEMS FDTD simulation."""
    sim_dir = Path(work_dir)
    script_path = build_openems_script(layout, stackup, sim_dir, cfg=cfg)
    if dry_run:
        return OpenEMSResult(script_path=script_path, executed=False)

    if not is_openems_available():
        raise RuntimeError(
            "CSXCAD/openEMS Python packages are not installed in this environment. "
            f"Generated simulation script at {script_path} (use dry_run=True to skip execution)."
        )

    subprocess.run([sys.executable, str(script_path)], check=True, cwd=str(sim_dir))
    res_data = json.loads((sim_dir / "openems_results.json").read_text(encoding="utf-8"))
    return OpenEMSResult(
        script_path=script_path,
        executed=True,
        freqs_hz=res_data["freqs_hz"],
        c_eff_ff=res_data["c_eff_ff"],
        r_series_ohm=res_data["r_series_ohm"],
        q_factor=res_data["q_factor"],
    )
