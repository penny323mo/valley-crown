"""Source-only optional catalog addition after distinct actual paid native role
receipt and source derivatives both independently verified. No old proxies."""
from pathlib import Path
import sys,hashlib,json,shutil
S,N,A,O=map(Path,sys.argv[1:]);H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();J=lambda f:json.loads(f.read_bytes())
# Exact actual native stage receipt must be separately pinned externally by
# root after genuine engine receipt and original PNG. No self-declared pass.
pin=J(N/'independent-armour-native-stage-pin.json');x=J(N/'actual-armour-stage.json');packet=J(N/'actual-armour-packet.json')
assert pin['schema']=='vc-independent-actual-paid-armour-native-stage-pin/1' and pin['actual_native_stage_verified'] and not pin['public']
for n in ('actual-armour-stage.json','actual-armour-packet.json','actual-armour-native.png'):assert H(N/n)==pin['files'][n]['sha256'] and (N/n).stat().st_size==pin['files'][n]['bytes']
assert x['actual_native_current'] and x['actual_paid_ordinary_model'] and x['actual_source_native_donor'] and x['triangles']==6199 and x['skins']>0 and x['tick']==packet['tick']==866 and x['actor']['kind']=='armour' and x['actor']['hp']==145 and x['actor'] in packet['actors']
m=J(S/'extended-role-source-derivatives.json');assert m['schema']=='vc-extended-licensed-native-role-source-derivatives/1' and m['source_pins_sha256']=='c14e76109a7bebd9fe4ed3942f8bc2ba409283ddeb779375d2b549a831b71f64' and H(S/'extended-role-source-derivatives.json')=='b6624a4a37036a98bd15a0416df30eb527f3574ea9a68b3a6aa0c859771ac3fe'
assert not O.exists();O.mkdir();c=J(A/'assembled-catalog.json');p=J(A/'verified-assets.json');assert not c['public_admission'] and not p['public'] and all(not r['key'].startswith('actor:armour:') for r in c['roles'])
credit=[q for q in c['roles'][0]['source_license_pins'] if q['source_path']=='rebuild/art/frontier_donor/ASSET-CREDITS.txt'];assert len(credit)==1 and credit[0]['sha256']=='398149b273785e110cbc38ea8afd1e0d83d01c6d4832056fd0b1005c3a7eddd3' and H(A/credit[0]['file'])==credit[0]['sha256']
for r in m['roles']:
 if not r['key'].startswith('actor:armour:'):continue
 assert r['source_triangles']==6199 and r['source_skin_count']==1 and r['exact_source_mesh_accessors_skin_animation'] and r['source_binary_prefix_exact'] and r['native_root_scale']==.78
 assert r['source_sha256']=='bfb7b378f58570a6fc6cbc8c41f45e7937f88dff9e734e25a84f53def3a97468' and H(S/r['file'])==r['sha256']
 rel='extended-roles/'+r['file'];f=O/rel;f.parent.mkdir(exist_ok=True);shutil.copyfile(S/r['file'],f)
 c['roles'].append({**r,'actual_reusable_audit':True,'source_license_pins':credit,'actual_native_paid_role_stage_sha256':H(N/'actual-armour-stage.json'),'actual_native_runtime_mesh_export_pending':True,'actual_native_role_geometry_verified':True,'actual_kind_paid_proof_pending':False,'file':rel})
 p['files'][rel]={'bytes':f.stat().st_size,'sha256':H(f)}
c['actual_extended_armour_candidate_only']=True;c['actual_extended_armour_stage_pin_sha256']=H(N/'independent-armour-native-stage-pin.json')
(O/'assembled-catalog.json').write_bytes((json.dumps(c,indent=2)+'\n').encode('utf-8'));p['catalog_sha256']=H(O/'assembled-catalog.json');(O/'verified-assets.json').write_bytes((json.dumps(p,indent=2)+'\n').encode('utf-8'))
print(H(O/'assembled-catalog.json'),H(O/'verified-assets.json'))
