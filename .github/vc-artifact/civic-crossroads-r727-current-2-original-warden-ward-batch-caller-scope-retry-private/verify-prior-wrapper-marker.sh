#!/usr/bin/env bash
set -euo pipefail
RETRY=$1
BATCH=$2
python - "$RETRY" "$BATCH" <<'PYWRAPPER'
import hashlib,json,sys
from pathlib import Path
r,b=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((r/'approved.json').read_bytes());assert a=={'schema':'vc-count2-original-warden-ward-batch-wrapper-only-private-retry/1','private':True,'public':False,'publish':False,'actual_previous_zero_job_workflow_run':52001019043,'actual_prior_batch_manifest_sha256':'6f60a3c619c4ed96874abf1d6f8c9caff2c4bb84080e05769cab4664e4190d30','checksum_manifest_sha256':H(r/'SHA256SUMS')}
assert H(b/'SHA256SUMS')=='6f60a3c619c4ed96874abf1d6f8c9caff2c4bb84080e05769cab4664e4190d30' and H(b/'approved.json')=='037a7cbf84a05d0d747a7e0e4dda7a0f9d0b72e01b406f5ddd066ea451d72b50'
PYWRAPPER
