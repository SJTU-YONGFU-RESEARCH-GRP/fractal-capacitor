"""GDSII export for CapacitorLayout using gdstk or a pure-Python binary GDSII fallback."""

from __future__ import annotations

import struct
from pathlib import Path

from momcap.geometry.base import CapacitorLayout
from momcap.stackup import StackupConfig

try:
    import gdstk  # type: ignore[import-not-found]

    HAS_GDSTK = True
except ImportError:
    gdstk = None
    HAS_GDSTK = False


def _gds_record(rec_type: int, data_type: int, payload: bytes = b"") -> bytes:
    length = 4 + len(payload)
    return struct.pack(">HBB", length, rec_type, data_type) + payload


def _gds_ascii(rec_type: int, text: str) -> bytes:
    raw = text.encode("ascii")
    if len(raw) % 2 == 1:
        raw += b"\x00"
    return _gds_record(rec_type, 0x06, raw)


def _gds_real8(val: float) -> bytes:
    """Encode a Python float as an 8-byte GDSII Excess-64 IBM floating point."""
    if val == 0.0:
        return b"\x00" * 8
    sign = 0x80 if val < 0 else 0x00
    val = abs(val)
    exp = 64
    while val >= 1.0:
        val /= 16.0
        exp += 1
    while val < 1.0 / 16.0:
        val *= 16.0
        exp -= 1
    mant = int(round(val * (1 << 56)))
    if mant >= (1 << 56):
        mant >>= 4
        exp += 1
    first_byte = sign | (exp & 0x7F)
    return struct.pack(">B", first_byte) + mant.to_bytes(7, "big")


def _export_gds_pure_python(layout: CapacitorLayout, stackup: StackupConfig, out_path: Path) -> Path:
    """Minimal spec-compliant binary GDSII writer (1 um user unit, 1 nm database unit)."""
    db_scale = 1000.0  # 1 um = 1000 dbu (1 nm)
    now_fields = (2026, 1, 1, 0, 0, 0, 2026, 1, 1, 0, 0, 0)
    bgn_payload = struct.pack(">12h", *now_fields)

    chunks: list[bytes] = [
        _gds_record(0x00, 0x02, struct.pack(">h", 600)),  # HEADER v6
        _gds_record(0x01, 0x02, bgn_payload),  # BGNLIB
        _gds_ascii(0x02, "MOMCAP_LIB"),  # LIBNAME
        _gds_record(0x03, 0x05, _gds_real8(1e-3) + _gds_real8(1e-9)),  # UNITS
        _gds_record(0x05, 0x02, bgn_payload),  # BGNSTR
        _gds_ascii(0x06, layout.name[:32]),  # STRNAME
    ]

    def _add_box(layer: int, datatype: int, x0: float, y0: float, x1: float, y1: float) -> None:
        ix0, iy0 = int(round(x0 * db_scale)), int(round(y0 * db_scale))
        ix1, iy1 = int(round(x1 * db_scale)), int(round(y1 * db_scale))
        xy = struct.pack(">10i", ix0, iy0, ix1, iy0, ix1, iy1, ix0, iy1, ix0, iy0)
        chunks.extend(
            [
                _gds_record(0x08, 0x00),  # BOUNDARY
                _gds_record(0x0D, 0x02, struct.pack(">h", layer)),  # LAYER
                _gds_record(0x0E, 0x02, struct.pack(">h", datatype)),  # DATATYPE
                _gds_record(0x10, 0x03, xy),  # XY
                _gds_record(0x11, 0x00),  # ENDEL
            ]
        )

    for r in layout.rects:
        m_layer = stackup.layers[r.layer_idx]
        _add_box(m_layer.gds_layer, m_layer.gds_datatype, r.x0, r.y0, r.x1, r.y1)

    for v in layout.vias:
        v_layer = stackup.via_between(v.lower_idx)
        if v_layer is not None:
            _add_box(v_layer.gds_layer, v_layer.gds_datatype, v.x0, v.y0, v.x1, v.y1)

    for p in layout.ports:
        m_layer = stackup.layers[p.layer_idx]
        ix, iy = int(round(p.x * db_scale)), int(round(p.y * db_scale))
        chunks.extend(
            [
                _gds_record(0x0C, 0x00),  # TEXT
                _gds_record(0x0D, 0x02, struct.pack(">h", m_layer.gds_layer)),  # LAYER
                _gds_record(0x16, 0x02, struct.pack(">h", m_layer.gds_datatype)),  # TEXTTYPE
                _gds_record(0x10, 0x03, struct.pack(">2i", ix, iy)),  # XY
                _gds_ascii(0x19, p.name),  # STRING
                _gds_record(0x11, 0x00),  # ENDEL
            ]
        )

    chunks.extend([_gds_record(0x07, 0x00), _gds_record(0x04, 0x00)])  # ENDSTR, ENDLIB
    out_path.write_bytes(b"".join(chunks))
    return out_path


def export_gds(layout: CapacitorLayout, stackup: StackupConfig, out_path: str | Path) -> Path:
    """Export `CapacitorLayout` to a GDSII file (using gdstk if installed, else binary fallback)."""
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    if HAS_GDSTK and gdstk is not None:
        lib = gdstk.Library(unit=1e-6, precision=1e-9)
        cell = lib.new_cell(layout.name)
        for r in layout.rects:
            m_layer = stackup.layers[r.layer_idx]
            cell.add(
                gdstk.rectangle(
                    (r.x0, r.y0),
                    (r.x1, r.y1),
                    layer=m_layer.gds_layer,
                    datatype=m_layer.gds_datatype,
                )
            )
        for v in layout.vias:
            v_layer = stackup.via_between(v.lower_idx)
            if v_layer is not None:
                cell.add(
                    gdstk.rectangle(
                        (v.x0, v.y0),
                        (v.x1, v.y1),
                        layer=v_layer.gds_layer,
                        datatype=v_layer.gds_datatype,
                    )
                )
        for p in layout.ports:
            m_layer = stackup.layers[p.layer_idx]
            cell.add(
                gdstk.Label(
                    p.name,
                    (p.x, p.y),
                    layer=m_layer.gds_layer,
                    texttype=m_layer.gds_datatype,
                )
            )
        lib.write_gds(path)
        return path

    return _export_gds_pure_python(layout, stackup, path)
