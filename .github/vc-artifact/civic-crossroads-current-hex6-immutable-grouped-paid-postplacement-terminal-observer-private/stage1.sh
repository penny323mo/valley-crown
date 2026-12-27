set -euo pipefail
P=".github/vc-artifact/civic-crossroads-current-hex6-immutable-grouped-paid-postplacement-terminal-observer-private"
[[ "$(gh api "repos/$GITHUB_REPOSITORY/commits/$GITHUB_SHA" --jq '.files[].filename')" == "$P/approved.json" ]]
(cd "$P";sha256sum -c SHA256SUMS)
python - "$P" <<'PYMARKER'
import json,sys,hashlib
from pathlib import Path
d=Path(sys.argv[1]);a=json.loads((d/'approved.json').read_bytes())
assert a['schema']=='vc-exact-hex6-immutable-grouped-paid-warm-private/1' and a['count']==6 and a['private'] and not a['public'] and not a['publish'] and a['actual_raw_pending'] and a['actual_predispatch_only_retry']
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

SIX=".github/vc-artifact/civic-crossroads-current-count6-presentation-explored-845-grouped-stable-private"
(cd "$SIX";sha256sum -c SHA256SUMS)
python - "$SIX" ".github/vc-artifact/civic-crossroads-current-count2-six-grouped-stable-compact-decoder-844-private" <<'PYSIXEXPLORED'
from pathlib import Path
import sys,hashlib,json
d,p=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((d/'approved.json').read_bytes());assert a['schema']=='vc-count6-presentation-explored-845-grouped-stable-private-activation/1' and a['private'] and not a['public'] and not a['publish'] and a['actual_browser_grouped_pending'] and a['actual_paid_cold_pending'] and a['actual_count2_source_unchanged']
assert H(d/'SHA256SUMS')==a['checksum_manifest_sha256'] and H(p/'approved.json')==a['actual_prior_marker_sha256'] and H(p/'manifest.json')==a['actual_prior_manifest'] and H(d/'manifest.json')==a['actual_new_manifest'] and H(d/'delta-manifest.json')==a['actual_delta_sha256'] and H(d/'qa-physical-explored-context-receipt.json')==a['actual_cpu_context_receipt_sha256'] and H(d/'run-count6-physical-explored-grouped.cjs')==a['actual_runner_sha256'] and H(d/'prior-actual-six-explored-hold-proof.json')==a['actual_prior_hold_proof_sha256']
q=json.loads((d/'prior-actual-six-explored-hold-proof.json').read_bytes());assert q['actual_both_6_arms_terminal'] and q['actual_manifest']==a['actual_prior_manifest']
name='crossroads-slot-inspect.cjs';f=p/name;assert H(f)=='41058e36e3fc7f0326225c1b4b6a65f0d3378ec8577e8d22c0d1bec86f460902';dest=d/name;assert not dest.exists();dest.write_bytes(f.read_bytes())
PYSIXEXPLORED

python - "$P" "$SIX" <<'PYPREPWARM'
from pathlib import Path
import hashlib,json,sys
d,p=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((d/'approved.json').read_bytes());assert H(d/'actual-prior-6-grouped-proof.json')==a['prior_grouped_proof_sha256']
q=json.loads((d/'actual-prior-6-grouped-proof.json').read_bytes());assert q==a['actual_prior_grouped'] and len(q)==1 and q[0]['viewport']==844 and all(x['checks']==37 and x['actualNativeIntentOnly'] and x['conclusion']=='success' for x in q)
for n,sha in [('actual-integrated-native-controls-6p.cjs','96d000daa84d448260a58b7d0502da9104304872be95ad8f240df27d70ab73ab'),('crossroads-slot-inspect.cjs','41058e36e3fc7f0326225c1b4b6a65f0d3378ec8577e8d22c0d1bec86f460902')]:
 f=p/n;assert H(f)==sha;dest=d/n;assert not dest.exists();dest.write_bytes(f.read_bytes())
PYPREPWARM

python - "$P" <<'PYHOLD'
from pathlib import Path
import json,hashlib,sys
d=Path(sys.argv[1]);a=json.loads((d/'approved.json').read_bytes());b=(d/'actual-prior-predispatch-hold.json').read_bytes()
assert hashlib.sha256(b).hexdigest()==a['actual_prior_predispatch_hold_sha256'] and json.loads(b)==a['actual_prior_predispatch_hold']
assert a['actual_prior_predispatch_hold']['actual_prior_native_requests']==0 and a['actual_prior_predispatch_hold']['actual_prior_native_replies']==0
PYHOLD

python - "$P" <<'PYDOWN'
from pathlib import Path
import json,hashlib,sys
d=Path(sys.argv[1]);a=json.loads((d/'approved.json').read_bytes());b=(d/'actual-prior-trusted-down-hold.json').read_bytes();assert hashlib.sha256(b).hexdigest()==a['actual_prior_trusted_down_hold_sha256'] and json.loads(b)==a['actual_prior_trusted_down_hold'] and a['actual_current_trusted_down_only'] and not a['actual_prior_trusted_down_hold']['actual_paid']
PYDOWN
node "$P/qa-trusted-down.cjs"

node "$P/qa-terminal-observer.cjs"
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17952660451" >"$O/prior-paid-partial-meta.json"
python - "$O/prior-paid-partial-meta.json" <<'PYTERMMETA'
import json,sys
m=json.load(open(sys.argv[1]));assert m['id']==17952660451 and m['size_in_bytes']==5511373 and m['digest']=='sha256:836f3229f179d2952c3e03c334908b2c2ccf2feaaa9081b2a08fe677817b8b46' and not m['expired'] and m['workflow_run']['id']==52048488300 and m['workflow_run']['head_sha']=='95dc820ff8fba66901c35fa8d4f69de57818c7d6'
PYTERMMETA
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 150 --max-filesize 5511373 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17952660451/zip" -o "$O/prior-paid-partial.zip"
python - "$P" "$O/prior-paid-partial.zip" <<'PYTERM'
from pathlib import Path
import hashlib,json,zipfile,sys
d,zp=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest()
a=json.loads((d/'approved.json').read_bytes());b=(d/'actual-prior-paid-partial-terminal.json').read_bytes();p=json.loads(b);assert H(b)==a['actual_prior_paid_partial_terminal_sha256'] and p==a['actual_prior_paid_partial_terminal'] and a['actual_fresh_disposable_match_only'] and a['actual_readonly_terminal_diagnostic_only'] and H(zp.read_bytes())==p['sha256']
with zipfile.ZipFile(zp) as z:
 assert z.testzip() is None;r=z.read('actual/receipt.json');assert H(r)==p['receipt_sha256'];q=json.loads(r);w=q['rawWorld'][-1]['actual'];v=w['replies'][0]['currentBuildEvidence'];assert len(q['checks'])==21 and all(x['ok'] for x in q['checks']) and len(w['requests'])==len(w['replies'])==1 and w['replies'][0]['accepted'] and v['bank']==p['actual_after_bank'] and v['ownVisibleSites'][0]['id']==p['actual_site'] and len(v['ownVisibleSites'][0]['footprint'])==19 and not q['actualPaid']['completed'] and not q['paid'] and not q['cold']
 assert len(q['actualPaid']['phases'])==4 and all(x['screenshotSamePhase'] for x in q['actualPaid']['phases'])
 for x in p['actual_phases']:assert H(z.read('actual/actual-paid-stage-'+str(x['phase'])+'.png'))==x['png_sha256']
assert H((d/'actual-completed-sat.json').read_bytes())==a['actual_completed_sat_sha256'];x=json.loads((d/'actual-completed-sat.json').read_bytes());assert x['nativeCount']==6 and x['nativeComplete'] and x['mask']==19 and x['triangles']==4856 and x['failed']==0
PYTERM
