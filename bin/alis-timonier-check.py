#!/usr/bin/env python3
"""Résultat de l'essai réel de Timonier (JSON), lu par l'agent Timonier et le rapport.

Usage : alis-timonier-check.py <sortie.json> <préfixe tmp> <init_rc> <status_rc> <test_rc>
                               <version aiad-sdd> <version opencode>

Le script shell `timonier_smoke` (bin/alis-cycle) écrit les sorties brutes dans
`<préfixe>.init.log`, `<préfixe>.status.json`, `<préfixe>.doctor.json` et
`<préfixe>.test.log` ; ce script les rassemble en un seul fichier.
"""

import json
import sys


def read(path: str) -> str:
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def as_json(text: str) -> object | None:
    start = text.find("{")
    if start < 0:
        return None
    try:
        return json.loads(text[start:])
    except ValueError:
        return None


def guard_loaded(doctor: object | None) -> bool | None:
    """Le garde est-il chargé par l'OpenCode installé ?

    None : non prouvé (doctor illisible, ou Timonier trop ancien pour ce contrôle).
    """
    if not isinstance(doctor, dict):
        return None
    for control in doctor.get("controles", []):
        if control.get("nom") == "Garde chargé par OpenCode":
            return {"ok": True, "ko": False}.get(control.get("etat"))
    return None


def main(argv: list[str]) -> int:
    out, tmp, init_rc, status_rc, test_rc, aiad_v, opencode_v = argv[1:8]
    test_log = read(tmp + ".test.log")
    lines = test_log.splitlines()
    doctor_raw = read(tmp + ".doctor.json")
    doctor = as_json(doctor_raw)
    result = {
        "aiad_sdd_version": aiad_v or None,
        "opencode_version": opencode_v or None,
        "tests": {
            "exit_code": int(test_rc),
            "summary": [ln for ln in lines if ln.startswith(("ℹ tests", "ℹ pass", "ℹ fail"))],
            "tail": lines[-30:] if int(test_rc) else [],
        },
        "init": {"exit_code": int(init_rc), "output": read(tmp + ".init.log")[-2000:]},
        "status": {"exit_code": int(status_rc), "json": as_json(read(tmp + ".status.json"))},
        "doctor": doctor or doctor_raw[-2000:],
        "guard_loaded": guard_loaded(doctor),
    }
    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
