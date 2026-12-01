"""Auto-generated openEMS FDTD simulation for hilbert_dense_3L_alternating_ord3."""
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
metal_mats = {}
for idx, box in enumerate(DATA["metal_boxes"]):
    key = (box["layer"], box["sigma"])
    if key not in metal_mats:
        metal_mats[key] = CSX.AddMaterial(f"Metal_{box['layer']}", kappa=box["sigma"])
    metal_mats[key].AddBox(box["start"], box["stop"], priority=10)

for idx, vbox in enumerate(DATA["via_boxes"]):
    key = (vbox["name"], vbox["sigma"])
    if key not in metal_mats:
        metal_mats[key] = CSX.AddMaterial(f"Via_{vbox['name']}", kappa=vbox["sigma"])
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

out = {
    "freqs_hz": freqs.tolist(),
    "c_eff_ff": c_eff_ff.tolist(),
    "r_series_ohm": r_s.tolist(),
    "q_factor": q_val.tolist(),
}
(SIM_DIR / "openems_results.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print("openEMS extraction complete:", SIM_DIR / "openems_results.json")
