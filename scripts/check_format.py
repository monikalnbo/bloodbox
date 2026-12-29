#!/usr/bin/env python3
"""Check logging/error spec presence and required sections."""
import pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent
spec = (root/"docs/logging-and-errors.md").read_text()
required = ["Log levels","Structured fields","Dual channel","Error pop-up",
            "Error codes","Exit codes","fingerprint","NO_COLOR","BB-E1001"]
missing = [r for r in required if r not in spec]
uml = (root/"docs/uml/README.md").read_text()
for r in ["System context","Seven layers","classDiagram","sequenceDiagram","stateDiagram"]:
    if r not in uml: missing.append(f"uml:{r}")
if missing:
    print("missing:", missing); sys.exit(1)
print("format spec check ok")
