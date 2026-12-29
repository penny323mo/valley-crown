"""Install R36's standalone native entry/AI/codec/proof into an isolated R35 Godot clone.

Refuses source identity drift and any replacement of historical/native files.
Does not edit project.godot, product menus, old storage, exports or PCK.
"""
import argparse
import hashlib
import json
from pathlib import Path


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def member(root: Path, name: str) -> Path:
    p = root / name
    if p.is_symlink() or not p.resolve().is_relative_to(root):
        raise ValueError(f"unsafe source member: {name}")
    return p


def install(project: Path) -> int:
    project = project.resolve()
    root = Path(__file__).resolve().parent
    if not (project / "project.godot").is_file():
        raise ValueError("exact isolated Godot project required")
    pins = json.loads((root / "native_input_pins.json").read_text())
    if pins["schema"] != "vc-r36-exact-source-inputs/1":
        raise ValueError("unexpected input pin schema")
    for name, expected in pins["baseline"].items():
        p = member(project, name)
        if not p.is_file() or digest(p) != expected:
            raise ValueError(f"baseline absent or drifted: {name}")
    pending = []
    for name, expected in pins["candidate"].items():
        p = member(root, name)
        if not p.is_file() or digest(p) != expected:
            raise ValueError(f"candidate absent or drifted: {name}")
        target = member(project, name)
        if target.exists() and (not target.is_file() or digest(target) != expected):
            raise ValueError(f"refuse source replacement: {name}")
        pending.append((target, p.read_bytes()))
    for target, data in pending:
        if not target.exists():
            target.write_bytes(data)
    return len(pending)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("isolated_r35_project", type=Path)
    print("Verified and installed", install(parser.parse_args().isolated_r35_project), "private source files")
