#!/usr/bin/env python3
"""Check the effective firmware identities of all three transport targets."""

import json
import re
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
result = subprocess.run(
    [root / ".venv/bin/pio", "project", "config", "--json-output"],
    cwd=root,
    check=True,
    capture_output=True,
    text=True,
)
config = {section: dict(options) for section, options in json.loads(result.stdout)}

identities = {
    "env:teensy41": (2001, 21660310),
    "env:teensy41-serial": (2002, 21660320),
    "env:teensy41-ethernet": (2003, 21660330),
}
identity_defines = re.compile(
    r"(?:^|\s)-D\s*(PROGRAMMOR_(?:FIRMWARE_VERSION|REPORTED_SERIAL_NUMBER))"
    r"(?:=(\S+))?(?=\s|$)"
)
for section, (firmware, serial) in identities.items():
    flags = config[section]["build_flags"]
    matched = identity_defines.findall(flags if isinstance(flags, str) else " ".join(flags))
    expected = {
        "PROGRAMMOR_FIRMWARE_VERSION": {str(firmware), f"{firmware}u"},
        "PROGRAMMOR_REPORTED_SERIAL_NUMBER": {str(serial), f"{serial}u"},
    }
    defines = dict(matched)
    if len(matched) != len(expected) or any(
        defines.get(name) not in values for name, values in expected.items()
    ):
        raise SystemExit(f"{section} must report firmware {firmware} and serial {serial}.")

print("Test Device firmware and serial identities passed.")
