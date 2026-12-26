"""After actual official R180 artifact proof: bind genuine local private site,
pinned dependency install and hosted Chromium receipt. No synthetic proof."""
from pathlib import Path
import sys,json,hashlib
D=Path(__file__).resolve().parent
assert len(sys.argv)==7
receipt_path,official_path,site,npm_root,chrome,out=map(Path,sys.argv[1:])
J=lambda p:json.loads(p.read_bytes());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
audit=J(receipt_path);official=J(official_path);src=J(D/'source-pins.json')
assert audit['actual_independent_artifact_pass'] and audit['source_commit']=='d4dcc3c14ba90c815af107ec609257bd6d757786' and audit['source_tree']=='2e055eaece0fe541ead99efa2b7e6c0d843010ca' and audit['entry_count']==1743 and audit['uid_count']==840 and audit['old_other_payloads_exact']==1739 and audit['all_46_old_scene_bytes_exact'] and audit['all_22_notice_bytes_unchanged'] and not audit['publish'] and not audit['release_ready']
assert H(official_path)==audit['official_audit_sha256'] and official['source_commit']==audit['source_commit'] and official['source_tree']==audit['source_tree'] and official['files']==audit['files']
files={p.relative_to(site).as_posix():{'bytes':p.stat().st_size,'sha256':H(p)}for p in site.rglob('*')if p.is_file()}
assert files==audit['files'] and files['index.pck']==audit['pack']
lock=J(npm_root/'package-lock.json');pins=J(D/'npm-integrity-pins.json')
for k,v in pins.items():
 r=lock['packages']['node_modules/'+k];assert r['version']==v['version'] and r['integrity']==v['integrity']
three=npm_root/'node_modules/three/build';modules={p.name:H(p)for p in three.glob('*.js')}
assert {'three.webgpu.js','three.core.js'}<=set(modules)
assert chrome.is_file()
p={'schema':'vc-r180-private-web-bridge-export-v1','base_source_commit':src['source_commit'],'base_source_tree':'e4225a421a4ee5cb391f7ed6e2d83a29f7d6dbfe','actual_source_commit':audit['source_commit'],'actual_source_tree':audit['source_tree'],'actual_source_patch':{'landscape_sha256':src['patched_landscape_sha256'],'bridge_sha256':src['bridge_sha256']},'publication':False,'private_candidate':True,'actual_pck_parse_proof':True,'independent_actual_audit_sha256':H(receipt_path),'actual_official_audit_sha256':H(official_path),'files':files,'three_build_files':modules,'hosted_chromium_sha256':H(chrome),'npm_lock_sha256':H(npm_root/'package-lock.json')}
with out.open('x') as f:json.dump(p,f,indent=2,sort_keys=True);f.write('\n')
