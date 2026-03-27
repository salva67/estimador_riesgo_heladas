from __future__ import annotations

from src.validators import validate_lat_lon

ARG_BBOX = {
    "lat_min": -55.5,
    "lat_max": -21.5,
    "lon_min": -73.5,
    "lon_max": -53.5,
}


def is_in_argentina_bbox(lat: float, lon: float) -> bool:
    return (
        ARG_BBOX["lat_min"] <= lat <= ARG_BBOX["lat_max"]
        and ARG_BBOX["lon_min"] <= lon <= ARG_BBOX["lon_max"]
    )


def assign_macrozone(lat: float, lon: float) -> str:
    validate_lat_lon(lat, lon)
    if not is_in_argentina_bbox(lat, lon):
        raise ValueError(
            "Este MVP está calibrado para Argentina. El punto ingresado quedó fuera del bounding box aproximado del país."
        )

    if lat >= -31.0:
        return "norte"
    if lat >= -37.0:
        return "nucleo"
    return "sur"
