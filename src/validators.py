from __future__ import annotations

import re

VALID_CROPS = {"trigo", "maiz"}


def validate_lat_lon(lat: float, lon: float) -> None:
    if not (-90 <= lat <= 90):
        raise ValueError("La latitud debe estar entre -90 y 90.")
    if not (-180 <= lon <= 180):
        raise ValueError("La longitud debe estar entre -180 y 180.")


def validate_crop(cultivo: str) -> str:
    cultivo = str(cultivo).strip().lower()
    if cultivo not in VALID_CROPS:
        raise ValueError(f"Cultivo inválido: {cultivo}. Debe ser uno de {sorted(VALID_CROPS)}")
    return cultivo


def parse_md(md: str) -> str:
    if not md:
        return md
    md = md.strip()
    if not re.fullmatch(r"\d{2}-\d{2}", md):
        raise ValueError("La fecha MM-DD debe tener formato MM-DD, por ejemplo 10-15.")
    month, day = map(int, md.split("-"))
    if not (1 <= month <= 12):
        raise ValueError("Mes inválido en MM-DD.")
    if not (1 <= day <= 31):
        raise ValueError("Día inválido en MM-DD.")
    return md
