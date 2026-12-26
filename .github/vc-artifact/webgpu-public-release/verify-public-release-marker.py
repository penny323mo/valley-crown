#!/usr/bin/env python3
# DORMANT exact release authorization guard; no marker produced.
from pathlib import Path
import json,hashlib,sys,re
D,T=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest()
a=json.loads((D/'approved-release.json').read_bytes());m=(D/'public-route-manifest.json').read_bytes();p=(D/'actual-admission.json').read_bytes();mf=json.loads(m);proof=json.loads(p)
assert a['schema']=='vc-actual-root-immutable-public-source-release-approval/1' and a['actual_root_public_release_approved'] is True
assert a['release_manifest_sha256']==H(m) and a['actual_admission_sha256']==H(p) and mf['schema']=='vc-content-addressed-public-route-files/1' and mf['public_mode_qualified'] and mf['public_deployment_pending']
assert proof['schema']=='vc-actual-independent-public-mode-admission/1' and proof['actual_private_public_mode_browser_pass'] and proof['actual_webgpu'] and proof['public_deployment_pending'] and proof['no_product_injection'] and proof['legacy_slots_unchanged'] and proof['release_manifest_sha256']==H(m)
assert proof['source_commit']==a['source_commit'] and proof['source_tree']==a['source_tree'] and proof['native_pck_sha256']==mf['native_pck_sha256'] and re.fullmatch('[0-9a-f]{40}',a['source_commit'])
route=mf['route_map_sha256'];assert re.fullmatch('[0-9a-f]{64}',route)
assert a['source_release_tag']=='webgpu-public-'+route and a['source_asset_name']=='webgpu-'+route+'.zip' and a['destination_repo']=='penny323mo/valley-crown-webgpu'
assert a['legacy_site_preserved'] is True and type(a['private_preflight_job_id']) is int and type(a['private_preflight_run_id']) is int and re.fullmatch('[0-9a-f]{40}',a['private_preflight_activation_commit']) and a['private_bundle_independent_audit_sha256']==H((D/'actual-private-bundle-independent-audit.json').read_bytes()) and type(a['private_preflight_artifact_id']) is int and a['private_preflight_artifact_id']>0 and type(a['private_preflight_outer_bytes']) is int and a['private_preflight_outer_bytes']>0 and re.fullmatch('[0-9a-f]{64}',a['private_preflight_outer_sha256'])
for n,v in [('approved-artifact-id',a['private_preflight_artifact_id']),('approved-tag',a['source_release_tag']),('approved-asset-name',a['source_asset_name']),('approved-source-commit',a['source_commit'])]:(T/n).write_text(str(v),encoding='ascii')
