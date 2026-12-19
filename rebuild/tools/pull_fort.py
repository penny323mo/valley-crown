"""Fetch a pinned CC0 1K glTF; stage a five-piece 512px kit."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from hashlib import md5
from io import BytesIO
from urllib.request import Request, urlopen
import json
import os
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / "art/fort-source.json").read_text())
dest = ROOT / "art/fort"
keep = {
    "tower_round", "wall_thick_straight_01", "wall_thin_gate_01",
    "wall_thin_straight_01", "wall_stairs_straight_01",
}
source = Path(os.environ["VC_ASSET_CACHE"]) if "VC_ASSET_CACHE" in os.environ else None

def fetch(pair):
    name, item = pair
    f = dest / name
    f.parent.mkdir(exist_ok=True, parents=True)
    original = source / ("modular_fort_01_1k.gltf" if name == "fort.gltf" else name) if source else None
    if original and original.is_file():
        data = original.read_bytes()
    else:
        req = Request(item["url"], headers={"User-Agent": "Valley-Crown-Asset-Build/1.0"})
        with urlopen(req, timeout=20) as reply:
            data = reply.read(item["size"] + 1)
    if len(data) != item["size"] or md5(data).hexdigest() != item["md5"]:
        raise ValueError(f"Source integrity check failed: {name}")
    if name == "fort.gltf":
        gltf = json.loads(data)
        selected = []
        for ix, node in enumerate(gltf["nodes"]):
            suffix = node.get("name", "").removeprefix("modular_fort_01_")
            if suffix in keep:
                node.update(name=suffix, translation=[0, 0, 0], rotation=[0, 0, 0, 1])
                selected.append(ix)
        if len(selected) != len(keep):
            raise ValueError("Unexpected module inventory")
        gltf["scenes"] = [{"nodes": selected}]
        gltf["scene"] = 0
        data = json.dumps(gltf).encode()
    elif name.endswith(".jpg"):
        with Image.open(BytesIO(data)) as im:
            im.thumbnail((512, 512), Image.Resampling.LANCZOS)
            output = BytesIO()
            im.save(output, format="JPEG", quality=86, optimize=True)
            data = output.getvalue()
    f.write_bytes(data)

with ThreadPoolExecutor(max_workers=5) as workers:
    list(workers.map(fetch, sorted(manifest["files"].items())))
print(f"Staged {len(manifest['files'])} verified CC0 source files")
