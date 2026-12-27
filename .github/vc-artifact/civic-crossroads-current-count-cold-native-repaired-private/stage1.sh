set -euo pipefail
P=".github/vc-artifact/civic-crossroads-current-count-cold-native-repaired-private"
[[ "$(gh api "repos/$GITHUB_REPOSITORY/commits/$GITHUB_SHA" --jq '.files[].filename')" == "$P/approved.json" ]]
(cd "$P";sha256sum -c SHA256SUMS)
python - "$P" <<'PYMARKER'
import json,sys,hashlib
from pathlib import Path
d=Path(sys.argv[1]);a=json.loads((d/'approved.json').read_bytes())
assert a['schema']=='vc-count-cold-native-repaired-private/1' and a['private'] and not a['public'] and not a['publish'] and a['actual_raw_pending']
assert a['actual_source_pin']['artifact']==17947837961 and a['actual_source_pin']['sha256']=='29d871e60403fbdeed8b104fe7b7da761c32160c8263edd3e03d768faf821614' and a['actual_source_pin']['bytes']==111191882 and a['actual_source_pin']['independent_all_844_verified']
assert hashlib.sha256((d/'SHA256SUMS').read_bytes()).hexdigest()==a['checksum_manifest_sha256']
PYMARKER
O="$RUNNER_TEMP/integrated-727-source-art-single-windows";mkdir -p "$O"
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17947837961" >"$O/reference-meta.json"
python - "$O/reference-meta.json" <<'PYMETA'
import json,sys
m=json.load(open(sys.argv[1]));assert m['id']==17947837961 and m['digest']=='sha256:29d871e60403fbdeed8b104fe7b7da761c32160c8263edd3e03d768faf821614' and m['size_in_bytes']==111191882 and not m['expired'] and m['workflow_run']['id']==52040376956 and m['workflow_run']['head_sha']=='4b093b785d1db5ce0486e566146f244242ccf81d'
PYMETA
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize 111191882 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17947837961/zip" -o "$O/reference.zip"
python "$P/unpack-reference.py" "$O/reference.zip" "29d871e60403fbdeed8b104fe7b7da761c32160c8263edd3e03d768faf821614" "$O/actual-844-stable-compact-decoder"
python "$P/verify-admission.py" "$P/admission"
mkdir -p "$O/transfer";cp -r "$P/admission/." "$O/transfer/"
(cd "$O/transfer";npm ci --ignore-scripts --no-audit --no-fund)

GROUP=".github/vc-artifact/civic-crossroads-current-count2-six-grouped-decoder-844-native-rails-private"
(cd "$GROUP";sha256sum -c SHA256SUMS)
python - "$GROUP" ".github/vc-artifact/civic-crossroads-current-count2-six-verified-decoder-pool-844-opening-private" <<'PYGROUPED'
from pathlib import Path
import sys,hashlib,json
d,p=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((d/'approved.json').read_bytes());assert a['schema']=='vc-count2-6-grouped-decoder-844-native-rails-private-activation/1' and a['private'] and not a['public'] and not a['publish'] and a['actual_browser_grouped_pending'] and a['actual_paid_cold_pending']
assert H(d/'SHA256SUMS')==a['checksum_manifest_sha256'] and H(p/'approved.json')==a['actual_prior_marker_sha256'] and H(p/'manifest.json')==a['actual_prior_manifest'] and H(d/'manifest.json')==a['actual_new_manifest'] and H(d/'delta-manifest.json')==a['actual_delta_sha256'] and H(d/'qa-count-grouped-native-inventory-receipt.json')==a['actual_cpu_native_inventory_receipt_sha256'] and H(d/'run-count-grouped-native-rails.cjs')==a['actual_runner_sha256'] and H(d/'independent-qualified-prior-proof.json')==a['actual_qualified_prior_proof_sha256']
q=json.loads((d/'independent-qualified-prior-proof.json').read_bytes());assert q['actual_decoder_full_two_count_success'] and q['actual_four_grouped_full_pair_success'] and q['actual_decoder_manifest']==a['actual_prior_manifest']
PYGROUPED

STABLE=".github/vc-artifact/civic-crossroads-current-count2-six-grouped-stable-compact-decoder-844-private"
(cd "$STABLE";sha256sum -c SHA256SUMS)
python - "$STABLE" ".github/vc-artifact/civic-crossroads-current-count2-six-grouped-decoder-844-native-rails-private" <<'PYSTABLE'
from pathlib import Path
import sys,hashlib,json
d,p=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((d/'approved.json').read_bytes());assert a['schema']=='vc-count2-six-grouped-stable-compact-decoder-844-private-activation/1' and a['private'] and not a['public'] and not a['publish'] and a['actual_browser_grouped_stable_pending'] and a['actual_paid_cold_pending']
assert H(d/'SHA256SUMS')==a['checksum_manifest_sha256'] and H(p/'approved.json')==a['actual_prior_marker_sha256'] and H(p/'manifest.json')==a['actual_prior_manifest'] and H(d/'manifest.json')==a['actual_new_manifest'] and H(d/'delta-manifest.json')==a['actual_delta_sha256'] and H(d/'qa-compact-native-layout-receipt.json')==a['actual_cpu_compact_receipt_sha256'] and H(d/'run-count-grouped-stable-compact-native-rails.cjs')==a['actual_runner_sha256'] and H(d/'prior-actual-grouped-matrix-proof.json')==a['actual_prior_grouped_matrix_proof_sha256']
q=json.loads((d/'prior-actual-grouped-matrix-proof.json').read_bytes());assert q['actual_all_four_prior_arms_terminal'] and q['actual_prior_product_manifest']==a['actual_prior_manifest']
assert H(d/'actual-integrated-native-controls-2p.cjs')=='e91a0b076869aaee700554be2f7812ef0bcaf8e942e83083a50c83e4520fe6d4' and H(d/'actual-integrated-native-controls-6p.cjs')=='6cd6f89728c07bacd22ba90a1cba2ae0abd8cffb55825aa035d32108806bcd90' and H(d/'qa-presentation-reground-receipt.json')=='7e3f7f2f8087efa99774ca49beb3170e7d7ae5c6609f61a6143dd48a1ef887fe'
name='crossroads-slot-inspect.cjs';f=p/name;assert H(f)=='41058e36e3fc7f0326225c1b4b6a65f0d3378ec8577e8d22c0d1bec86f460902';dest=d/name;assert not dest.exists();dest.write_bytes(f.read_bytes())
PYSTABLE

PAID=".github/vc-artifact/civic-crossroads-current-square2-grouped-stable-paid-cold-private"
(cd "$PAID";sha256sum -c SHA256SUMS)
python - "$PAID" ".github/vc-artifact/civic-crossroads-current-count2-six-grouped-stable-compact-decoder-844-private" <<'PYSQUAREPAID'
from pathlib import Path
import sys,hashlib,json
d,p=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((d/'approved.json').read_bytes());assert a['schema']=='vc-square2-grouped-stable-paid-cold-private-activation/1' and a['private'] and not a['public'] and not a['publish'] and a['actual_paid_cold_pending'] and a['actual_6p_paid_unqualified']
assert H(d/'SHA256SUMS')==a['checksum_manifest_sha256'] and H(p/'approved.json')==a['actual_prior_marker_sha256'] and H(p/'manifest.json')==a['actual_candidate_manifest'] and H(d/'prior-qualified-square2-ui-proof.json')==a['actual_prior_ui_proof_sha256'] and H(d/'run-count2-grouped-paid-cold.cjs')==a['actual_runner_sha256']
q=json.loads((d/'prior-qualified-square2-ui-proof.json').read_bytes());assert q['actual_ui_complete'] and q['actual_checks']==36 and not q['actual_previous_paid'] and not q['actual_previous_cold'] and q['actual_manifest']==a['actual_candidate_manifest']
for name,sha in [('actual-integrated-native-controls-2p.cjs','e91a0b076869aaee700554be2f7812ef0bcaf8e942e83083a50c83e4520fe6d4'),('crossroads-slot-inspect.cjs','41058e36e3fc7f0326225c1b4b6a65f0d3378ec8577e8d22c0d1bec86f460902')]:
 f=p/name;assert H(f)==sha;dest=d/name;assert not dest.exists();dest.write_bytes(f.read_bytes())
PYSQUAREPAID

gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17948177088" >"$O/paid-meta.json"
python - "$O/paid-meta.json" <<'PYPAIDMETA'
import json,sys
m=json.load(open(sys.argv[1]));assert m['id']==17948177088 and m['digest']=='sha256:ad49da17df083c9050cd8bc88a5030d431c128043ffde33b71872d3daf8932df' and m['size_in_bytes']==9326192 and not m['expired'] and m['workflow_run']['id']==52035496551 and m['workflow_run']['head_sha']=='93d21084d0af92215afb5cb50e627be11778e023'
PYPAIDMETA
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 150 --max-filesize 9326192 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17948177088/zip" -o "$O/prior-paid.zip"
python - "$O" <<'PYPAIDBYTES'
import zipfile,json,hashlib,sys
from pathlib import Path
o=Path(sys.argv[1]);p=o/'prior-paid.zip';H=lambda b:hashlib.sha256(b).hexdigest()
assert H(p.read_bytes())=='ad49da17df083c9050cd8bc88a5030d431c128043ffde33b71872d3daf8932df'
with zipfile.ZipFile(p) as z:
 assert z.testzip() is None
 r=z.read('actual/receipt.json');b=z.read('actual/actual-paid-barracks-trained-spear-v3-2p.transport.json')
 assert H(r)=='d16c7c6dc1f6bda09fbd8c72cd0971dfa1f31b78d713fa3131330e72804bf958' and H(b)=='5d4b593622f6de46ce779a84cabd2f1fe4444278285d818902a17d91a0227695' and len(b)==19971
 t=json.loads(r);assert t['paid'] and not t['cold'] and t['actualPhysicalContextClosed'] and len(t['checks'])==34 and all(x['ok'] for x in t['checks'])
 (o/'prior-paid-receipt.json').write_bytes(r);(o/'prior-paid-seed.json').write_bytes(b)
PYPAIDBYTES

gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17950471625" >"$O/native-meta.json"
python - "$O/native-meta.json" <<'PYNEW'
import json,sys
m=json.load(open(sys.argv[1]));assert m['id']==17950471625 and m['digest']=='sha256:78beb0191d1715890dbdd0ac26d5ebbe7a1d9bcd43179c73ade647d8ab868d91' and m['size_in_bytes']==67480212 and not m['expired'] and m['workflow_run']['id']==52045491813
PYNEW
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize 67480212 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17950471625/zip" -o "$O/native-ref.zip"
python "$P/bind-native.py" "$O/actual-844-stable-compact-decoder" "$O/native-ref.zip"
python - "$O/actual-844-stable-compact-decoder/manifest.json" <<'PYHASH'
import hashlib,sys
assert hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest()=='232047d80c898256cf84e12b21d3b3fa770e237575dcc693e33f2bc3b2ed93e1'
PYHASH
cp "$PAID/actual-integrated-native-controls-2p.cjs" "$P/"
cp "$PAID/crossroads-slot-inspect.cjs" "$P/"
