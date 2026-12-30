#!/usr/bin/env python3
"""Private R86 native forest A/B source composition. No runtime, import, export, browser."""
import argparse, hashlib, json, pathlib, shutil
W=pathlib.Path(__file__).resolve().parent.parent
P=W/'vc-r86-native-dense-forest-pilot-463-source'
PROOF=W/'vc-r86-native-dense-forest-pilot-native-proof/actual-native-receipt.json'
R85=W/'vc-r85-native-worker-forest-hold-source'
PILOT_RECEIPT='3723f78f20d088c4a465cacad92570301982a88590f2173228fe2d67fcafe562'
PILOT_PROOF='e02ba58b9783517726f9383065cdfdfff998524701cd0d9e185ffbb37dca1b3c'
OLD='f1a8c8eefa8edecb386ca91d998ab509580c24180f02d3e0d2d6a3625d3aac5d'
PINS={'frontier_r82_native_environment.gd':OLD,'frontier_r83_native_worker_detail.gd':'721f34a75f9d4739c88c8e57fb04d38b313590f842fd0730737c96c5b262ed9e','frontier_r51_spacing_view.gd':'8345a698e8c035904a002be149b70a898ac1cbe0397870a1875fa18035efc0b2','frontier_r86_tactical_camera.gd':'407bc9328a6e009029c36c35715289f456187293bbbbeb114ae6e66c19c5870e'}
PILOT='edfb567224f9dec1ec77a099e4f4ba15bf22c74424237306fafa40025b3eac1c'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def scan(p):return {x.relative_to(p).as_posix():h(x) for x in sorted(p.rglob('*')) if x.is_file()}
def sub(r,n):return {k:v for k,v in r.items() if (n=='full' or n=='source' and not k.startswith('.godot/') or n=='import' and k.startswith('.godot/imported/'))}
def write(p,obj):p.write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n');return h(p)
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('base',type=pathlib.Path,help='frozen camera+worker source directory containing project and manifests');a.add_argument('out',type=pathlib.Path);a.add_argument('--base-full-manifest-sha256',required=True);a.add_argument('--base-source-manifest-sha256',required=True);a.add_argument('--base-import-manifest-sha256',required=True);a=a.parse_args()
    b=a.base.resolve();o=a.out.resolve();assert not o.exists() and b!=o and b not in o.parents
    assert h(P/'source-receipt.json')==PILOT_RECEIPT and h(PROOF)==PILOT_PROOF
    r=scan(b/'project')
    for n in ['source','import','full']:
        f=b/f'{n}-files.json';assert h(f)==getattr(a,f'base_{n}_manifest_sha256') and json.loads(f.read_text())==sub(r,n),f'exact base {n} inventory mismatch'
    assert all(r.get(k)==v for k,v in PINS.items()),'exact camera/worker/quality-hold source pins mismatch'
    r85=json.loads((R85/'import-files.json').read_text())
    assert all(r.get(k)==v for k,v in r85.items()),'base native inherited import changed'
    pr=scan(P/'project'); rece=json.loads((P/'source-receipt.json').read_text())
    for n in ['source','import','full']:
        f=P/f'{n}-files.json';assert h(f)==rece[n][1] and json.loads(f.read_text())==sub(pr,n)
    assert pr['frontier_r82_native_environment.gd']==PILOT
    source_add={k:v for k,v in pr.items() if k.startswith('art/native-r86-forest/')}
    import_add={k:v for k,v in pr.items() if k.startswith('.godot/imported/tevy-european-beech-lod2-standard')}
    assert len(source_add)==15 and len(import_add)==10
    extra=source_add|import_add
    assert not set(extra)&r.keys(),'target must not already contain pilot assets'
    assert 'proof_r86_native_dense_forest.gd' not in r and 'proof_r86_native_dense_forest.gd' not in pr
    o.mkdir();shutil.copytree(b/'project',o/'project')
    for k,v in extra.items():
        p=o/'project'/k;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(P/'project'/k,p);assert h(p)==v
    shutil.copy2(P/'project/frontier_r82_native_environment.gd',o/'project/frontier_r82_native_environment.gd')
    new=scan(o/'project');assert new==(r|extra|{'frontier_r82_native_environment.gd':PILOT})
    assert scan(b/'project')==r,'base changed during copy'
    assert all(new[k]==v for k,v in PINS.items() if k!='frontier_r82_native_environment.gd')
    result={'schema':'vc-r88-private-r86-native-forest-camera-worker-source-overlay/1','base_full_sha256':a.base_full_manifest_sha256,'pilot_receipt_sha256':PILOT_RECEIPT,'pilot_actual_native_receipt_sha256':PILOT_PROOF,'private_pilot_enabled':True,'quality_admitted':False,'base_unchanged':True,'camera_worker_source_exact':{k:v for k,v in PINS.items() if k!='frontier_r82_native_environment.gd'},'exact_added_source':source_add,'exact_added_imported_bytes':import_add,'changed_only_existing_file':'frontier_r82_native_environment.gd','actual_imports_reused_from_prior_verified_4_6_3':True,'combined_project_check_only':False,'combined_actual_runtime':False,'editor_and_uid_cache_inherited_base_requires_exporter_reconciliation_if_needed':True,'export':False,'browser':False,'push':False}
    for n in ['source','import','full']:
        rows=sub(new,n);f=o/f'{n}-files.json';result[n]=[len(rows),write(f,rows)]
    print(write(o/'source-receipt.json',result))
if __name__=='__main__':main()
