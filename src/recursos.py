"""Resolución de rutas de recursos en desarrollo y en ejecutables PyInstaller."""

from __future__ import annotations

import sys
from pathlib import Path


def carpeta_assets() -> Path:
    """Devuelve la carpeta assets junto al código o dentro de la extracción PyInstaller."""
    directorio_temporal = getattr(sys, "_MEIPASS", None)
    if getattr(sys, "frozen", False) and directorio_temporal is not None:
        return Path(directorio_temporal) / "assets"
    return Path(__file__).resolve().parent / "assets"


def ruta_recurso(*partes: str) -> Path:
    """Construye la ruta absoluta de un recurso contenido en assets."""
    return carpeta_assets().joinpath(*partes)
