#!/usr/bin/env python3
"""Source-only verification; never invokes Godot."""
import hashlib
import json
from pathlib import Path
P=Path(__file__).resolve().parent
R46=Path("/tmp/vc-r46-native-route-proof/project")
R56=Path("/tmp/vc-r56-prep/economy-progression")
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
base=json.loads((P/"r46-closure-pins.json").read_text())
overlay=json.loads((P/"overlay-pins.json").read_text())
assert not base.keys() & overlay.keys(), "overlay touches baseline"
for rel,want in base.items():
    assert digest(P/"project"/rel)==want, rel
    if R46.exists(): assert digest(R46/rel)==want, f"original changed: {rel}"
for rel,want in overlay.items():
    assert digest(P/"project"/rel)==want, rel
    if rel.startswith("frontier_r56") and R56.exists(): assert digest(R56/rel)==want, rel
source_tree={str(p.relative_to(P/"project")) for p in (P/"project").rglob("*") if p.is_file() and ".godot" not in p.relative_to(P/"project").parts}
assert source_tree==base.keys()|overlay.keys(), "unexpected pre-import closure file"
print(json.dumps({"pass":True,"kind":"source-only full pins; no Godot parse/run","r46_files":len(base),"r56_additions":len(overlay),"hardlinked_large_assets":sum((P/"project"/rel).stat().st_nlink>1 for rel in base),"r46_original_verified":R46.exists(),"r56_original_verified":R56.exists()}))
