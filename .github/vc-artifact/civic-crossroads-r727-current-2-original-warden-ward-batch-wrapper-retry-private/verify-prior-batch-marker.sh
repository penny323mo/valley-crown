#!/usr/bin/env bash
set -euo pipefail
BATCH=$1
K=$2
python - "$BATCH" "$K" <<'PYBATCH'
import json,hashlib,sys
from pathlib import Path
b,k=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(k/'SHA256SUMS')=='fdfe469e24598ae983c4f896b350ced7eb43009f2d9fcd3ad7d066cafdfdcba3' and H(k/'approved.json')=='9451fa0d6a3edefa1352774dc37be8865c22f9f0115868559d3dd003968c5b7c'
a=json.loads((b/'approved.json').read_bytes());assert a=={'schema':'vc-count2-original-warden-ward-static-batch-private/1','private':True,'public':False,'publish':False,'live':False,'playable':False,'actual_prior_count2_draw_hold_artifact':17932676798,'actual_prior_count2_draw_hold_receipt_sha256':'ae73ad681807004d7436e0e1a2e801256dbf866d0edd4948cde28c0572d77835','actual_original_strict_draw_cap':196,'actual_exact_ward_cpu_proof_sha256':'9f9f30f30436ac6515b81e29292a836435122c5b710723af7439ff0a45afb9c8','checksum_manifest_sha256':H(b/'SHA256SUMS')}
p=json.loads((b/'actual-ward-batch-cpu-proof.json').read_bytes());assert H(b/'actual-ward-batch-cpu-proof.json')==a['actual_exact_ward_cpu_proof_sha256'] and p['sourceTriangles']==p['actualAfterTriangles']==2054 and p['sourceMeshes']==14 and p['actualAfterMeshes']==9 and p['actualTransformedAttributeBytesEqual'] and p['actualQuantizedSourceVerticesDecoded']==168
PYBATCH
