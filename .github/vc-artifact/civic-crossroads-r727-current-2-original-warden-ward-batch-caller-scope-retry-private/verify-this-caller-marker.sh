#!/usr/bin/env bash
set -euo pipefail
THIS=$1
RETRY=$2
python - "$THIS" "$RETRY" <<'PYTHIS'
import hashlib,json,sys
from pathlib import Path
t,r=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((t/'approved.json').read_bytes());assert a=={'schema':'vc-count2-warden-ward-batch-caller-scope-only-private-retry/1','private':True,'public':False,'publish':False,'actual_prior_unbound_caller_run':52001425430,'actual_prior_unbound_caller_job':160782348874,'actual_prior_hold_record_sha256':'67714436b9b7d2dbd98fdccb1a1f05e2bd028370664b8ba4ee1075db3c161e9a','checksum_manifest_sha256':H(t/'SHA256SUMS')}
assert H(r/'SHA256SUMS')=='7367efbde4d7a05f65450c4b61e49d2fb8ffae69776b3d6ef3bc6a1cedd46381' and H(r/'approved.json')=='e005e33b94222188ba970963debac48588aa93b7577cc8bf91e98ede69ba2b75' and H(t/'actual-prior-caller-hold.json')==a['actual_prior_hold_record_sha256']
PYTHIS
