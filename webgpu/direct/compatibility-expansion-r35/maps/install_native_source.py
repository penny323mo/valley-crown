"""Install isolated R35 source variant into an explicitly private Godot source tree.

Never replaces old native files, PCK, export settings, project, or product routes.
Run with the exact recovered R32 source project as input; refuses base drift.
"""
import argparse
import hashlib
from pathlib import Path

BASE_SHA = {
    "frontier_v15_civic_crossroads_geometry.gd": "069e68047125c57ee9dd2617f089ef75e8df406d793031b72ad38e04b4204aa1",
    "frontier_v15_civic_crossroads_pockets.gd": "8ab14c5aeeebca64e2d1bfe67a605326f6de1504076c4050ec66c6b368f067e3",
    "frontier_v15_civic_crossroads_roster.gd": "01449172513babf5346fbe53d7122acf74007614afa4e6bd32a8fbd3653d7d99",
    "frontier_v17_civic_crossroads_timber_match.gd": "0067e929f598c4965dbc77e09d9e6863789622821b675683e93a796165016691",
}
CANDIDATES = {
    "frontier_v35_civic_crossroads_food_access_geometry.gd": "f97c3de2427f2cae9d8341488608cf053cd7d4163fbaf21a3f48bca14b60faeb",
    "frontier_v35_civic_crossroads_food_access_match.gd": "7151c1aa9cb56ab54aac88f18f0d98133063ee06ce3459913ceb6ca644845e09",
    "frontier_v35_civic_crossroads_food_access_pockets.gd": "45d633432a6af9376a41b2edcbbc0fdff296e22dc59961d21c2c0593c462873e",
    "frontier_v35_civic_crossroads_food_access_roster.gd": "af81e0821ba467b3832f05d06e2bde068b30dcf019ae79454159330fa3ad104c",
    "r35_native_food_access_proof.gd": "a947c1835d9477e1fdfc6c4214785a2b09b2db67d434208f16f7a9f80a7ae191",
}
def sha(b):
    return hashlib.sha256(b).hexdigest()
def install(project: Path):
    root = Path(__file__).resolve().parent
    assert (project / "project.godot").is_file(), "expected Godot project"
    for name, expected in BASE_SHA.items():
        assert sha((project / name).read_bytes()) == expected, f"baseline drift: {name}"
    pairs = []
    for name, expected in CANDIDATES.items():
        payload = (root / name).read_bytes()
        assert sha(payload) == expected, f"candidate drift: {name}"
        target = project / name
        assert not target.exists() or target.read_bytes() == payload, f"refuse replacement: {name}"
        pairs.append((target,payload))
    for target,payload in pairs:
        if not target.exists():
            target.write_bytes(payload)
    return len(pairs)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("private_project", type=Path)
    args = ap.parse_args()
    print("Installed", install(args.private_project), "private candidate source/proof files. No old files changed.")
