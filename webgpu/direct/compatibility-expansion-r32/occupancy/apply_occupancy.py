#!/usr/bin/env python3
"""Apply R32 paid-deployment occupancy fix to the exact baseline source.

The authoritative source tree has multiple old snapshots with this filename.
Fail closed on the R31 exact blob rather than editing an accidental version.
"""
import hashlib
import pathlib
import sys

BASE_BLOB = "a471fab78361dd963ddb7f75f711c4a0bccabca9"
OUTPUT_SHA256 = "805bd2aeb7d4c8fb9006958a02633180d51d436ea380552487103ea89ea7ac5f"

def apply(source: pathlib.Path, output: pathlib.Path) -> None:
    raw = source.read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    if blob != BASE_BLOB:
        raise RuntimeError(f"R32 baseline mismatch {blob}, expected {BASE_BLOB}")
    body = raw.decode("utf-8")
    replacements = [
        ("func facility_deployment(s:Dictionary)->Dictionary:", "func facility_deployment(s:Dictionary,occupied:Dictionary={})->Dictionary:"),
        ("\t\tif not reachable.has(c):continue\n\t\tvar clear:int=dirs.filter", "\t\tif not reachable.has(c) or occupied.has(c):continue\n\t\tvar clear:int=dirs.filter"),
        ("func _train_tick():\n\tfor s in sites:", "func _train_tick():\n\t# Live cell occupancy is sampled lazily for paid deployments only. Do\n\t# not affect route search, movement, or the exploratory deployment helper.\n\tvar occupied:Dictionary={}\n\tvar occupancy_ready:=false\n\tfor s in sites:"),
        ("\t\t\tvar deployment:=facility_deployment(s)\n", "\t\t\tif not occupancy_ready:\n\t\t\t\tfor actor:Dictionary in people.values():\n\t\t\t\t\tif actor.hp>0.0:occupied[actor.pos]=true\n\t\t\t\toccupancy_ready=true\n\t\t\tvar deployment:=facility_deployment(s,occupied)\n"),
        ("\t\t\tvar troop_id:=_spawn(s.owner,item.kind,deployment.cell)\n", "\t\t\tvar troop_id:=_spawn(s.owner,item.kind,deployment.cell)\n\t\t\t# A second facility completing in this same tick must not reuse it.\n\t\t\toccupied[deployment.cell]=true\n"),
    ]
    for old, new in replacements:
        if body.count(old) != 1:
            raise RuntimeError(f"Unexpected patch match count: {old}")
        body = body.replace(old, new, 1)
    encoded = body.encode("utf-8")
    if hashlib.sha256(encoded).hexdigest() != OUTPUT_SHA256:
        raise RuntimeError("R32 patched output digest mismatch")
    output.write_bytes(encoded)
    print(OUTPUT_SHA256)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: apply_occupancy.py BASELINE.gd PATCHED.gd")
    apply(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]))
