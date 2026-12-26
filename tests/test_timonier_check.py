import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parent.parent / "bin" / "alis-timonier-check.py"
spec = importlib.util.spec_from_file_location("timonier_check", SCRIPT)
assert spec and spec.loader
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


@pytest.mark.parametrize(
    ("doctor", "expected"),
    [
        ({"controles": [{"nom": "Garde chargé par OpenCode", "etat": "ok"}]}, True),
        ({"controles": [{"nom": "Garde chargé par OpenCode", "etat": "ko"}]}, False),
        ({"controles": [{"nom": "Garde chargé par OpenCode", "etat": "inconnu"}]}, None),
        ({"controles": [{"nom": "Plugin de garde", "etat": "ok"}]}, None),
        (None, None),
    ],
)
def test_guard_loaded(doctor: object, expected: bool | None) -> None:
    assert check.guard_loaded(doctor) is expected
