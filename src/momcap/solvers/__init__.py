"""Pluggable EM and quasi-static solver backends (openEMS and DeviceCAD)."""

from momcap.solvers.devicecad_backend import (
    DeviceCADConfig,
    DeviceCADResult,
    is_devicecad_available,
    parse_devicecad_cap_matrix,
    prepare_devicecad_job,
    run_devicecad,
)
from momcap.solvers.openems_backend import (
    OpenEMSConfig,
    OpenEMSResult,
    build_openems_script,
    is_openems_available,
    run_openems,
)

__all__ = [
    "OpenEMSConfig",
    "OpenEMSResult",
    "build_openems_script",
    "is_openems_available",
    "run_openems",
    "DeviceCADConfig",
    "DeviceCADResult",
    "is_devicecad_available",
    "parse_devicecad_cap_matrix",
    "prepare_devicecad_job",
    "run_devicecad",
]
