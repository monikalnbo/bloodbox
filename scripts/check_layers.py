#!/usr/bin/env python3
"""Fail if a module references a layer it may not depend on, if any
layer has fewer than 10 modules, or if a module lacks README/interface."""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent
layers = ["domain","application","infrastructure","interfaces","observability","security","shared"]
allowed = {
 "domain": {"domain","shared"},
 "application": {"application","domain","shared"},
 "infrastructure": {"infrastructure","domain","shared"},
 "interfaces": {"interfaces","application","observability","shared"},
 "observability": {"observability","shared"},
 "security": {"security","domain","shared"},
 "shared": {"shared"},
}
errors = []
for layer in layers:
    mods = [d for d in (root/layer).iterdir() if d.is_dir()]
    if len(mods) < 10:
        errors.append(f"{layer}: only {len(mods)} modules (<10)")
    for mod in mods:
        if not (mod/"README.md").exists():
            errors.append(f"{layer}/{mod.name}: missing README.md")
        blood = list(mod.glob("*.blood"))
        if not blood:
            errors.append(f"{layer}/{mod.name}: missing interface .blood")
        for f in blood:
            for ref in re.findall(r"bloodbox\.(\w+)\.", f.read_text()):
                if ref not in allowed[layer]:
                    errors.append(f"{layer}/{mod.name}: illegal dependency on {ref}")
for wf in (root/".github/workflows").glob("*.yml"):
    text = wf.read_text()
    if "|| true" in text or "continue-on-error: true" in text:
        errors.append(f"{wf.name}: error downgrading forbidden (|| true / continue-on-error)")
if errors:
    print("\n".join(errors)); sys.exit(1)
print("layer check ok: 7 layers, >=10 modules each, dependencies inward only")
