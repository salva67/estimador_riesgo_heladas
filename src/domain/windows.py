from __future__ import annotations

from src.validators import parse_md, validate_crop


DEFAULT_WINDOWS = {
    "trigo": {
        "norte": {
            "start_md": "09-15",
            "end_md": "10-10",
            "description": "Floración típica de trigo - norte",
        },
        "nucleo": {
            "start_md": "10-01",
            "end_md": "10-25",
            "description": "Floración típica de trigo - núcleo",
        },
        "sur": {
            "start_md": "10-20",
            "end_md": "11-15",
            "description": "Floración típica de trigo - sur",
        },
    },
    "maiz": {
        "norte": {
            "start_md": "04-01",
            "end_md": "04-30",
            "description": "Helada temprana típica de maíz - norte",
        },
        "nucleo": {
            "start_md": "03-15",
            "end_md": "04-20",
            "description": "Helada temprana típica de maíz - núcleo",
        },
        "sur": {
            "start_md": "03-01",
            "end_md": "04-10",
            "description": "Helada temprana típica de maíz - sur",
        },
    },
}


def get_crop_window(cultivo: str, macrozone: str, override: dict | None = None) -> dict:
    cultivo = validate_crop(cultivo)
    if override:
        start_md = parse_md(override["start_md"])
        end_md = parse_md(override["end_md"])
        return {
            "start_md": start_md,
            "end_md": end_md,
            "description": override.get("description", "ventana manual"),
        }

    try:
        window = DEFAULT_WINDOWS[cultivo][macrozone]
    except KeyError as exc:
        raise ValueError(f"No existe ventana por defecto para cultivo={cultivo}, macrozona={macrozone}") from exc
    return window.copy()
