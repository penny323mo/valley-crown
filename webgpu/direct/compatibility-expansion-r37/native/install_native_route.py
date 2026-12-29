"""Install the separate R37 six-player UI/slot route into a disposable full R36 Godot tree.
Does not change project.godot, default launch scene, native PCK or any previous files.
A model-only R36 clone is insufficient: the full authorized R32 art and UI sources are required.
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
        raise ValueError("full isolated Godot project required")
    pins = json.loads((root / "native_route_input_pins.json").read_text())
    if pins["schema"] != "vc-r37-exact-native-route-inputs/1":
        raise ValueError("unexpected input pin schema")
    baseline = {}
    for p in project.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(project)
        if (any(part.startswith(".") for part in rel.parts)
            or p.suffix in {".uid", ".import"}
            or p.name.startswith(("frontier_v37_", "r37_native_"))):
            continue
        if p.suffix in {".gd", ".gdshader", ".tscn", ".godot"} or rel.parts[0] in {"art", "ui"}:
            baseline[str(rel)] = digest(member(project, str(rel)))
    payload = "".join(f"{name}\0{expected}\n" for name, expected in sorted(baseline.items())).encode()
    if len(baseline) != pins["baseline"]["count"] or hashlib.sha256(payload).hexdigest() != pins["baseline"]["sha256"]:
        raise ValueError(f"baseline absent or drifted: found {len(baseline)} pinned source and asset paths")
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
    parser.add_argument("isolated_full_r36_project", type=Path)
    print("Verified and installed", install(parser.parse_args().isolated_full_r36_project), "private route source files")
