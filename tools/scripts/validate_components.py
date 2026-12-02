#!/usr/bin/env python3
"""Validiert pcb/bauteile-lib/components.json gegen schema.json (Verify-Gate 1)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
LIB = ROOT / "pcb" / "bauteile-lib"


def validate(data: dict, schema: dict, path: str = "$") -> list[str]:
    errors = []
    stype = schema.get("type")
    if stype == "object":
        if not isinstance(data, dict):
            return [f"{path}: expected object, got {type(data).__name__}"]
        for key, sub in schema.get("properties", {}).items():
            if key in data:
                errors += validate(data[key], sub, f"{path}.{key}")
        for req in schema.get("required", []):
            if req not in data:
                errors.append(f"{path}: missing required '{req}'")
    elif stype == "array":
        if not isinstance(data, list):
            return [f"{path}: expected array"]
        for i, item in enumerate(data):
            errors += validate(item, schema.get("items", {}), f"{path}[{i}]")
    elif stype == "string" and not isinstance(data, str):
        errors.append(f"{path}: expected string")
    return errors


def main() -> int:
    comp_file = LIB / "components.json"
    schema_file = LIB / "schema.json"
    if not comp_file.exists() or not schema_file.exists():
        print(f"❌ fehlt: {comp_file if not comp_file.exists() else schema_file}")
        return 1
    data = json.loads(comp_file.read_text())
    schema = json.loads(schema_file.read_text())
    errors = validate(data, schema)
    if errors:
        for e in errors[:20]:
            print(f"❌ {e}")
        return 1
    n = sum(len(v) if isinstance(v, list) else 1
            for v in data.get("components", {}).values()) if isinstance(data.get("components"), dict) else "?"
    print(f"✅ components.json valid ({n} Komponenten)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
