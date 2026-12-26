from pathlib import Path
import sys,json,hashlib,shutil
Q,S,N,G,A,O=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda p:json.loads(p.read_bytes());GBlob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
p=J(Q/'independent-actual-static-ram-wire-guard.json');assert H(Q/'independent-actual-static-ram-wire-guard.json')=='96a97f734ea6e99dd3b5cc6388af9f3451af4abb52124ccebd2117c32f448d87'
for n in ['actual-native-packet.json','receipt.json','actual-native-same-state.png','actual.exit','actual.log']:assert H(N/n)==p['actual_files']['results/actual-4/'+n]['sha256']
s=J(N/'actual-native-packet.json');r=J(N/'receipt.json');assert s['tick']==3100 and s['hud']['age']==3 and r['checks']==570 and not r['failures'] and len(p['actual_paid_ram_rows'])==2 and all(x in s['actors'] and x['hp']==140 and 'visual' not in x for x in p['actual_paid_ram_rows'])
m=J(S/'extended-role-source-derivatives.json');assert H(S/'extended-role-source-derivatives.json')=='b6624a4a37036a98bd15a0416df30eb527f3574ea9a68b3a6aa0c859771ac3fe'
assert not O.exists();O.mkdir();c=J(A/'assembled-catalog.json');v=J(A/'verified-assets.json');assert c['actual_extended_armour_candidate_only'] and not c['public_admission'] and not v['public'] and all(not x['key'].startswith('actor:siege_crew:') for x in c['roles'])
credit=[x for x in c['roles'][0]['source_license_pins'] if x['source_path']=='rebuild/art/frontier_donor/ASSET-CREDITS.txt'];assert len(credit)==1 and H(A/credit[0]['file'])==credit[0]['sha256']=='398149b273785e110cbc38ea8afd1e0d83d01c6d4832056fd0b1005c3a7eddd3'
def add(rel,data):
 f=O/rel;assert not f.exists() and rel not in v['files'];f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(data);v['files'][rel]={'bytes':f.stat().st_size,'sha256':H(f)};return f
src=J(Q/'source-pins.json');assert H(Q/'source-pins.json')=='7c054cc4d7547fa76789b677b99d5b659f2e9236f3d15f915cb6aaa93391a760'
for x in src['actual_existing_source_pins']:
 b=(G/x['source_path']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'] and GBlob(b)==x['git_blob'];rel='advanced-settlement/'+x['file'];add(rel,b)
 if x['file']=='SIEGE-WORKSHOP-CREDITS.txt':credit.append({'source_path':x['source_path'],'file':rel,'bytes':x['bytes'],'sha256':x['sha256']})
for x in m['roles']:
 if not x['key'].startswith('actor:siege_crew:'):continue
 assert x['static_native_role'] and x['source_skin_count']==0 and not x['source_animations'] and x['source_triangles']==7304 and x['native_root_scale']==.145 and x['source_sha256']=='a5cf618cf157aeccea1754d878b3afe8ca315d9edcf73039f02a08f223bfc4f4' and x['exact_source_mesh_accessors_skin_animation'] and H(S/x['file'])==x['sha256']
 rel='extended-roles/'+x['file'];add(rel,(S/x['file']).read_bytes());c['roles'].append({**x,'file':rel,'actual_reusable_audit':True,'source_license_pins':credit,'actual_native_static_role_stage_sha256':H(N/'receipt.json'),'actual_native_role_geometry_verified':True,'actual_kind_paid_proof_pending':False})
rows=[]
for x in r['advanced_facts']['crops']:
 f=next((a for a in s['sites']if a['id']==x['farm'] and a['kind']=='farm' and a['owner']==x['seat'] and a['done']),None);z=next((a for a in s['stocks']if a['id']==x['stock']and a['kind']==0 and a['owner']==x['seat']),None)
 if f and z:assert f['cell']==z['cell'] and not any(a['id']==z['id']for a in s['nonwood_stock_art_current']['rows']);rows.append({'farm':x['farm'],'stock':x['stock'],'seat':x['seat']})
assert {x['stock']for x in rows}=={78,79}
add('advanced-settlement/actual-current-farm-crops.json',(json.dumps({'schema':'vc-actual-frozen-paid-farm-crop-relation/1','native_packet_sha256':H(N/'actual-native-packet.json'),'native_receipt_sha256':H(N/'receipt.json'),'rows':rows,'public':False},indent=2)+'\n').encode())
c['actual_static_siege_candidate_only']=True;c['actual_static_siege_native_proof_sha256']=H(Q/'independent-actual-static-ram-wire-guard.json')
(O/'assembled-catalog.json').write_bytes((json.dumps(c,indent=2)+'\n').encode());v['catalog_sha256']=H(O/'assembled-catalog.json');(O/'verified-assets.json').write_bytes((json.dumps(v,indent=2)+'\n').encode());print(H(O/'assembled-catalog.json'),H(O/'verified-assets.json'))
