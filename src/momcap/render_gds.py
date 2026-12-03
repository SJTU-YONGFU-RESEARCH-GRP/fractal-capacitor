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

# Website neo-brutalist palette on warm cream background (#fbf7ec)
_WEBSITE_METAL_PALETTE = [
    ("#17becf", "#092629", 9),   # Layer 0 (M1): Cyan
    ("#8275e8", "#3b3087", 5),   # Layer 1 (M2): Purple
    ("#f27457", "#4a3630", 10),  # Layer 2 (M3): Coral
    ("#0d9488", "#064e47", 11),  # Layer 3 (M4): Teal
]
_WEBSITE_VIA_COLOR = ("#ffc83e", "#151b20", 0)  # Solid yellow-gold + ink border
_WEBSITE_BG_HEX = "#fbf7ec"
_WEBSITE_BG_RGB = (251, 247, 236)
_WEBSITE_INK_RGB = (21, 27, 32)


def is_klayout_available(klayout_cmd: str = "klayout") -> bool:
    """Return True if KLayout CLI is available on PATH."""
    return shutil.which(klayout_cmd) is not None


def write_klayout_lyp(
    stackup: StackupConfig,
    lyp_path: str | Path,
    visible_layers: set[tuple[int, int]] | None = None,
    theme: str = "default",
) -> Path:
    """Write a KLayout `.lyp` layer-properties XML file matching `stackup` GDS layers."""
    metal_palette = _WEBSITE_METAL_PALETTE if theme == "website" else _METAL_PALETTE
    via_color = _WEBSITE_VIA_COLOR if theme == "website" else _VIA_COLOR
    entries: list[str] = []
    for idx, layer in enumerate(stackup.layers):
        fill_c, frame_c, dither = metal_palette[idx % len(metal_palette)]
        vis = "true" if (visible_layers is None or (layer.gds_layer, layer.gds_datatype) in visible_layers) else "false"
        entries.append(
            f"""  <properties>
    <frame-color>{frame_c}</frame-color>
    <fill-color>{fill_c}</fill-color>
    <frame-brightness>0</frame-brightness>
    <fill-brightness>0</fill-brightness>
    <dither-pattern>I{dither}</dither-pattern>
    <line-style/>
    <valid>true</valid>
    <visible>{vis}</visible>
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
        fill_c, frame_c, dither = via_color
        vis = "true" if (visible_layers is None or (via.gds_layer, via.gds_datatype) in visible_layers) else "false"
        entries.append(
            f"""  <properties>
    <frame-color>{frame_c}</frame-color>
    <fill-color>{fill_c}</fill-color>
    <frame-brightness>0</frame-brightness>
    <fill-brightness>0</fill-brightness>
    <dither-pattern>I{dither}</dither-pattern>
    <line-style/>
    <valid>true</valid>
    <visible>{vis}</visible>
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
if bg_color:
    lv.set_config("background-color", bg_color)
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
    visible_layers: set[tuple[int, int]] | None = None,
    theme: str = "default",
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
            lyp_path = write_klayout_lyp(stackup, tmp / "stackup.lyp", visible_layers=visible_layers, theme=theme)
            lyp_arg = str(lyp_path)

        env = os.environ.copy()
        env.setdefault("QT_QPA_PLATFORM", "offscreen")

        bg_color = _WEBSITE_BG_HEX if theme == "website" else ("#ffffff" if white_background else "")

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
            f"bg_color={bg_color}",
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


def render_gds_4panel(
    gds_path: str | Path,
    out_png: str | Path,
    stackup: StackupConfig,
    panel_size: int = 800,
    white_background: bool = True,
    klayout_cmd: str = "klayout",
    theme: str = "default",
) -> Path:
    """Render a 2x2 composite PNG: Combined (all layers+vias) and per-layer+via views."""
    from PIL import Image, ImageDraw, ImageFont

    layers = stackup.layers
    vias = stackup.vias

    def _lpair(idx: int) -> tuple[int, int]:
        return (layers[idx].gds_layer, layers[idx].gds_datatype)

    def _vpair(idx: int) -> tuple[int, int]:
        return (vias[idx].gds_layer, vias[idx].gds_datatype)

    panels: list[tuple[str, set[tuple[int, int]] | None]] = [
        ("Combined (All Layers + Vias)", None),
    ]
    if len(layers) >= 1:
        vis1 = {_lpair(0)} | ({_vpair(0)} if len(vias) >= 1 else set())
        lbl1 = f"{layers[0].name} + {vias[0].name}" if len(vias) >= 1 else layers[0].name
        panels.append((lbl1, vis1))
    if len(layers) >= 2:
        vis2 = {_lpair(1)} | ({_vpair(1)} if len(vias) >= 2 else set())
        lbl2 = f"{layers[1].name} + {vias[1].name}" if len(vias) >= 2 else layers[1].name
        panels.append((lbl2, vis2))
    else:
        panels.append(("M2 (N/A in 1L)", set()))
    if len(layers) >= 3:
        panels.append((layers[2].name, {_lpair(2)}))
    else:
        panels.append((f"M3 (N/A in {len(layers)}L)", set()))

    out = Path(out_png).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    header_h = 44
    pad = 16
    canvas_w = 2 * panel_size + 3 * pad
    canvas_h = 2 * (panel_size + header_h) + 3 * pad
    if theme == "website":
        bg = _WEBSITE_BG_RGB
        fg = _WEBSITE_INK_RGB
        border_rgb = _WEBSITE_INK_RGB
    else:
        bg = (255, 255, 255) if white_background else (20, 20, 20)
        fg = (20, 20, 20) if white_background else (240, 240, 240)
        border_rgb = (200, 200, 200)
    canvas = Image.new("RGB", (canvas_w, canvas_h), bg)
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf", 24)
    except OSError:
        font = ImageFont.load_default()

    with tempfile.TemporaryDirectory(prefix="momcap_4panel_") as tmpdir:
        tmp = Path(tmpdir)
        for idx, (title, vis) in enumerate(panels):
            col = idx % 2
            row = idx // 2
            x0 = pad + col * (panel_size + pad)
            y0 = pad + row * (panel_size + header_h + pad)
            draw.text((x0 + 8, y0 + 8), title, fill=fg, font=font)
            if vis is not None and len(vis) == 0:
                msg = "Not in stackup"
                bbox = draw.textbbox((0, 0), msg, font=font)
                tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
                draw.text(
                    (x0 + (panel_size - tw) // 2, y0 + header_h + (panel_size - th) // 2),
                    msg,
                    fill=(140, 135, 125),
                    font=font,
                )
            else:
                sub_png = render_gds_to_image(
                    gds_path=gds_path,
                    out_png=tmp / f"panel_{idx}.png",
                    stackup=stackup,
                    width=panel_size,
                    height=panel_size,
                    white_background=white_background,
                    klayout_cmd=klayout_cmd,
                    visible_layers=vis,
                    theme=theme,
                )
                with Image.open(sub_png) as im:
                    canvas.paste(im.convert("RGB"), (x0, y0 + header_h))
            draw.rectangle([x0, y0 + header_h, x0 + panel_size - 1, y0 + header_h + panel_size - 1], outline=border_rgb, width=2)

    canvas.save(out)
    return out
