from src.domain.windows import get_crop_window


def test_get_default_window_trigo_nucleo():
    window = get_crop_window("trigo", "nucleo")
    assert window["start_md"] == "10-01"
    assert window["end_md"] == "10-25"
