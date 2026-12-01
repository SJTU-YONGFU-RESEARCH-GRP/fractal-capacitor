"""Headless KLayout GDSII-to-PNG renderer with FreePDK45/BEOL layer styling."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

from momcap.export_gds import export_gds
from momcap.geometry.base import CapacitorLayout
from momcap.stackup import StackupConfig

# High-contrast, colorblind-friendly palette on white background (M1..M4 + Vias)
_METAL_PALETTE = [
    ("#1f77b4", "#15527d", 9),   # Layer 0 (e.g. M1): Blue, diagonal hatch
    ("#2ca02c", "#1b6b1b", 5),   # Layer 1 (e.g. M2): Green, cross/light hatch
    ("#d62728", "#8f191a", 10),  # Layer 2 (e.g. M3): Red, reverse diagonal
    ("#9467bd", "#5e3e7a", 11),  # Layer 3 (e.g. M4): Purple
]
_VIA_COLOR = ("#ff7f0e", "#a85000", 0)  # Solid orange-gold for vias


def is_klayout_available(klayout_cmd: str = "klayout") -> bool:
    """Return True if KLayout CLI is available on PATH."""
    return shutil.which(klayout_cmd) is not None


def write_klayout_lyp(stackup: StackupConfig, lyp_path: str | Path) -> Path:
    """Write a KLayout `.lyp` layer-properties XML file matching `stackup` GDS layers."""
    entries: list[str] = []
    for idx, layer in enumerate(stackup.layers):
        fill_c, frame_c, dither = _METAL_PALETTE[idx % len(_METAL_PALETTE)]
        entries.append(
            f"""  <properties>
    <frame-color>{frame_c}</frame-color>
    <fill-color>{fill_c}</fill-color>
    <frame-brightness>0</frame-brightness>
    <fill-brightness>0</fill-brightness>
    <dither-pattern>I{dither}</dither-pattern>
    <line-style/>
    <valid>true</valid>
    <visible>true</visible>
    <transparent>false</transparent>
    <width>1</width>
    <marked>false</marked>
    <xfill>false</xfill>
    <animation>0</animation>
    <name>{escape(layer.name)} ({layer.gds_layer}/{layer.gds_datatype})</name>
    <source>{layer.gds_layer}/{layer.gds_datatype}@1</source>
  </properties>"""
        )

    for via in stackup.vias:
        fill_c, frame_c, dither = _VIA_COLOR
        entries.append(
            f"""  <properties>
    <frame-color>{frame_c}</frame-color>
    <fill-color>{fill_c}</fill-color>
    <frame-brightness>0</frame-brightness>
    <fill-brightness>0</fill-brightness>
    <dither-pattern>I{dither}</dither-pattern>
    <line-style/>
    <valid>true</valid>
    <visible>true</visible>
    <transparent>false</transparent>
    <width>1</width>
    <marked>false</marked>
    <xfill>false</xfill>
    <animation>0</animation>
    <name>{escape(via.name)} ({via.gds_layer}/{via.gds_datatype})</name>
    <source>{via.gds_layer}/{via.gds_datatype}@1</source>
  </properties>"""
        )

    xml = '<?xml version="1.0" encoding="utf-8"?>\n<layer-properties>\n' + "\n".join(entries) + "\n</layer-properties>\n"
    out = Path(lyp_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(xml, encoding="utf-8")
    return out


_KLAYOUT_SCRIPT = """import pya

app = pya.Application.instance()
mw = app.main_window()
mw.load_layout(input_gds, 0)
lv = mw.current_view()
if lyp_file:
    lv.load_layer_props(lyp_file)
if white_bg == "1":
    lv.set_config("background-color", "#ffffff")
    lv.set_config("grid-visible", "false")
    lv.set_config("text-visible", "true")
    lv.set_config("default-text-size", "0.15")
lv.max_hier()
lv.zoom_fit()
lv.save_image(output_png, int(img_w), int(img_h))
"""


def render_gds_to_image(
    gds_path: str | Path,
    out_png: str | Path,
    stackup: StackupConfig | None = None,
    width: int = 1200,
    height: int = 900,
    white_background: bool = True,
    klayout_cmd: str = "klayout",
) -> Path:
    """Render a GDSII file to a PNG image using headless KLayout."""
    if not is_klayout_available(klayout_cmd):
        raise RuntimeError(f"KLayout executable '{klayout_cmd}' not found on PATH.")

    gds = Path(gds_path).resolve()
    if not gds.exists():
        raise FileNotFoundError(f"GDS file not found: {gds}")

    png = Path(out_png).resolve()
    png.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="momcap_klayout_") as tmpdir:
        tmp = Path(tmpdir)
        script_path = tmp / "render.py"
        script_path.write_text(_KLAYOUT_SCRIPT, encoding="utf-8")

        lyp_arg = ""
        if stackup is not None:
            lyp_path = write_klayout_lyp(stackup, tmp / "stackup.lyp")
            lyp_arg = str(lyp_path)

        env = os.environ.copy()
        env.setdefault("QT_QPA_PLATFORM", "offscreen")

        cmd = [
            klayout_cmd,
            "-z",
            "-rd",
            f"input_gds={gds}",
            "-rd",
            f"output_png={png}",
            "-rd",
            f"lyp_file={lyp_arg}",
            "-rd",
            f"img_w={width}",
            "-rd",
            f"img_h={height}",
            "-rd",
            f"white_bg={'1' if white_background else '0'}",
            "-r",
            str(script_path),
        ]
        subprocess.run(cmd, check=True, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    if not png.exists():
        raise RuntimeError(f"KLayout finished without creating {png}")
    return png


def render_layout_to_image(
    layout: CapacitorLayout,
    stackup: StackupConfig,
    out_png: str | Path,
    width: int = 1200,
    height: int = 900,
    white_background: bool = True,
) -> Path:
    """Export `layout` to a temporary GDSII and render it to PNG via KLayout."""
    with tempfile.TemporaryDirectory(prefix="momcap_gds_") as tmpdir:
        gds_path = export_gds(layout, stackup, Path(tmpdir) / f"{layout.name}.gds")
        return render_gds_to_image(
            gds_path=gds_path,
            out_png=out_png,
            stackup=stackup,
            width=width,
            height=height,
            white_background=white_background,
        )
