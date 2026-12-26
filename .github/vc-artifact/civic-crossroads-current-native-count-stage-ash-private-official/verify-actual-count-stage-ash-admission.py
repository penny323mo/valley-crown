#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,io,zipfile,re,subprocess,sys,os
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda b:json.loads(b)
C=lambda x:(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
RECORDS=json.loads("[{\"arm\":\"ash3\",\"id\":17927335308,\"name\":\"actual-private-merged-native-ash-seat-3-not-public\",\"bytes\":10619397,\"sha256\":\"a41a8498da21cf77a1c6d0e3dc04631e8f5c8bf7b149f47472b847bffc64b3ca\",\"run\":51985791216,\"job\":160732437134,\"job_name\":\"ash (3)\",\"activation\":\"bd9ab5f0d66272875a4caf1ee9c38ada09c49c75\"},{\"arm\":\"ash2\",\"id\":17926783149,\"name\":\"actual-private-merged-native-ash-seat-2-not-public\",\"bytes\":10585924,\"sha256\":\"850ffe430b74c64fe14c211d0dd8444282f8b209d05b1656d7787f8b3990febc\",\"run\":51985791216,\"job\":160732437165,\"job_name\":\"ash (2)\",\"activation\":\"bd9ab5f0d66272875a4caf1ee9c38ada09c49c75\"},{\"arm\":\"count\",\"id\":17926549329,\"name\":\"actual-private-merged-native-count-parity-not-public\",\"bytes\":417952,\"sha256\":\"f7b3abda5dae4931f6c9f4fdd776ade9509dcd1883b94777b49558bb2f003010\",\"run\":51985791216,\"job\":160732437077,\"job_name\":\"count\",\"activation\":\"bd9ab5f0d66272875a4caf1ee9c38ada09c49c75\"},{\"arm\":\"four\",\"id\":17927595014,\"name\":\"actual-private-merged-native-stage-four-not-public\",\"bytes\":283631,\"sha256\":\"f8914c9386a1dff6e5757d614bc7eb2e07863f6c19b1b47dd8bb073471427226\",\"run\":51986821066,\"job\":160735675397,\"job_name\":\"four\",\"activation\":\"5ba9e98e27a7defddb5df55c23525c267c25085b\"},{\"arm\":\"warehouse\",\"id\":17927098446,\"name\":\"actual-private-merged-native-stage-warehouse-not-public\",\"bytes\":249544,\"sha256\":\"650140df06bd245272e0805a83e3df78fde6be9b87a297b3c5f159e82fa43b62\",\"run\":51986821066,\"job\":160735675074,\"job_name\":\"warehouse\",\"activation\":\"5ba9e98e27a7defddb5df55c23525c267c25085b\"}]")
B='frontier_v21_crossroads_webgpu_bridge.gd';L='frontier_v15_civic_crossroads_product_landscape_view.gd'
SHAS={B:'9adfa9e62731a7f2c573f4daf33db3ec4cc84d379a6a6515877406d4e0e69be6',L:'adbed294e78e6dc6e03bb688add930e99dc81fe6f73da5021a9182002da56c75','frontier_v25_current_ash_settlement_authority.gd':'926c914c6b6138a559412cf6c586f63fc935821b151d0843662e4c37708de62d'}
PCK='8822fc592f1f3cea03a2e4312684991fa334e8d05508c6876e8a9abf70bd8f9d'
def actual_log(z,name):
 assert z.read(name+'.exit')==b'0\n'
 log=z.read(name+'.log').decode(errors='replace')
 assert not re.search(r'(?im)^(?:ERROR:|SCRIPT ERROR:|Parse Error:|SHADER ERROR|Shader compilation|R185_NATIVE HOLD|WARNING: ObjectDB instances leaked)',log),name
def norm(pkt):
 q=J(json.dumps(pkt));q.pop('sequence');q.pop('ash_settlement_authority',None)
 for a in q['actors']:
  if isinstance(a.get('visual'),dict):a['visual'].pop('phase',None)
 return q
def ash_audit(z,seat):
 import base64
 actual_log(z,'parser');actual_log(z,'results/actual')
 p=J(z.read('native-source/source-pins.json'));assert p['actual_official_pck_sha256']==PCK and all(p['research_sources'][n]==h for n,h in SHAS.items())
 for n in p['actual_notice_paths']:
  b=z.read('results/native-notices/'+n.replace('/','__'));r=p['actual_packed_resources'][n];assert len(b)==r['bytes'] and H(b)==r['sha256']
 assert len(p['actual_notice_paths'])==22
 r=J(z.read('results/receipt.json'));m=J(z.read('results/actual-ash-source-matrix.json'))
 a=J(z.read('results/independent-actual-ash-source-audit.json'));w=J(z.read('results/independent-actual-v25-wire-close-audit.json'))
 assert r['native_only'] and not r['webgpu_rendered'] and not r['actual_product_scenario'] and not r['failures'] and not m['errors'] and not m['public'] and m['native_target_seat']==seat
 assert r['actual_ash_source_matrix']==m and r['actual_ash_captured']==m['actual_captured'] and m['actual_market_paid_current'] and not m['actual_render_material_qualified']
 for k,fee in {'housing':[0,45,0],'barracks':[0,70,0],'market':[0,90,25]}.items():
  orders=[x for x in r['market_facts']['orders'] if x['kind']==k];assert {x['seat']for x in orders}=={0,1,2,3} and len(orders)==4
  assert all(x['accepted'] and [a-b for a,b in zip(x['pre_bank'],x['post_bank'])]==fee and r['market_facts']['completion'][str(x['site'])]>=x['tick'] for x in orders)
 assert len(r['market_facts']['age_orders'])==4 and all(x['accepted'] and [a-b for a,b in zip(x['pre_bank'],x['post_bank'])]==[80,60,30] for x in r['market_facts']['age_orders'])
 assert all(x['bank']==x['expected'] and x['age']==2 and x['market_count']==1 for x in r['market_facts']['accounting']) and all(x['expected']==x['actual'] for x in r['advanced_facts']['actual_accounting'])
 assert a['actual_native_source_qualified'] and a['actual_native_target_seat']==seat and a['actual_checks']==r['checks'] and a['actual_source_matrix_sha256']==H(z.read('results/actual-ash-source-matrix.json')) and a['actual_gpu_material_qualification_pending'] and a['actual_zero_native_errors']
 assert w['actual_native_source_qualified'] and w['actual_persistent_wire_default_off_parity'] and w['actual_retreat_and_partial_negative'] and not w['actual_gpu_material_qualified'] and w['actual_native_wire_bridge_source_sha256']==SHAS[B]
 assert len(r['actual_wire_samples'])==7 and r['actual_wire_samples']==m['actual_wire_samples'] and len(m['actual_source_geometry_receipts'])==4
 def curr(t,c):
  x,y=c;n=t['radius'];i=(y+n)*t['width']+x+n
  return max(abs(x),abs(y))<n and t['current'][i]>0 and t['explored'][i]>0 and t['known'][i] in (1,2,3)
 def terrain(pkt):
  t=pkt['terrain'];assert t['width']==257 and t['radius']==128 and not t['hex']
  for k in ('current','explored','known'):t[k]=base64.b64decode(t[('known_terrain' if k=='known' else k)+'_b64'],validate=True);assert len(t[k])==257**2
  return t
 seen=set();partial=0;seq=0;session=None
 for x in r['actual_wire_samples']:
  tag=x['tag'];offraw=z.read('results/wire-'+tag+'-off.json');onraw=z.read('results/wire-'+tag+'-on.json')
  assert H(offraw)==x['off_sha256'] and H(onraw)==x['on_sha256'] and 0<len(offraw)<=2097152 and 0<len(onraw)<=2097152
  off,on=J(offraw),J(onraw);assert 'ash_settlement_authority' not in off and norm(off)==norm(on)
  assert off['sequence']==x['off_sequence'] and on['sequence']==x['on_sequence']==off['sequence']+1 and off['sequence']>seq and on['session']==off['session']==x['session'] and on['tick']==off['tick']==x['tick'];seq=on['sequence'];session=off['session'] if session is None else session;assert x['session']==session
  auth=on['ash_settlement_authority'];assert auth['schema']=='vc-current-ash-settlement-authority/1' and auth['eligible'] and auth['actual_full_current_only'] and auth['no_new_model_geometry'] and not auth['public']
  assert [row['key']for row in auth['rows']]==x['keys']
  t=terrain(on)
  for row in auth['rows']:
   kind=row['kind'];assert row['team']==1 and row['complete'] and len(set(map(tuple,row['cells'])))=={'town_center':81,'housing':9,'barracks':21,'market':21}[kind] and all(curr(t,c)for c in row['cells'])
   p=next(q for q in on['keeps' if kind=='town_center' else 'sites']if q['id']==row['id']);assert p['team']==1 and p['world']==row['pose']['world'] and p['cell']==row['cell'] and abs(p['yaw']-row['pose']['yaw'])<1e-6
   if kind=='town_center':assert p['alive'] and set(map(tuple,row['cells']))=={(row['cell'][0]+i,row['cell'][1]+j)for i in range(-4,5)for j in range(-4,5)}
   else:assert p['done'] and p['kind']==kind and p['owner']==row['owner'] and p['footprint']==row['cells']
  if tag.startswith('current-'):assert x['expected_key'] in x['keys'];seen.add(x['expected_key'])
  elif tag in ('home-before-scout','home-after-retreat'):assert not auth['rows']
  elif tag=='partial-centre-current':
   missing=x['absent_key'];assert missing==m['actual_partial_key'] and missing not in x['keys'];ty,i=missing.split(':');p=next(q for q in on['keeps' if ty=='keep' else 'sites']if q['id']==int(i));assert curr(t,p['cell'])
   cells=[(p['cell'][0]+i,p['cell'][1]+j)for i in range(-4,5)for j in range(-4,5)]if ty=='keep' else p['footprint'];assert any(not curr(t,c)for c in cells);partial+=1
 assert seen==set(m['actual_captured'])==set(w['actual_four_complete_current_source_keys']) and partial==1
 for src in m['actual_source_geometry_receipts']:
  row=src['actual_native_row'];pre='ash-'+row['kind']+'-'+str(row['id']);raw=z.read('results/'+pre+'-native-packet.json');assert H(raw)==src['actual_packet_sha256'] and row in J(raw)['ash_settlement_authority']['rows']
  geo=z.read('results/'+src['actual_geometry_file']);assert H(geo)==src['actual_geometry_sha256'] and len(geo)==src['actual_geometry_bytes'];assert src['actual_full_native_current_mask'] and not src['actual_render_material_qualified'] and not src['actual_gameplay_mutation']
  png=z.read('results/'+pre+'-native.png');assert H(png)==m['actual_captured'][row['key']]['actual_native_png_sha256']
 return {'actual_checks':r['checks'],'actual_current_complete_keys':sorted(seen),'actual_wire_samples':7,'actual_default_off_and_partial_retreat_parity':True,'actual_native_seat':seat,'actual_source_geometry_hashes':{x['actual_native_row']['kind']:x['actual_geometry_sha256']for x in m['actual_source_geometry_receipts']},'actual_native_source_audit_sha256':H(z.read('results/independent-actual-ash-source-audit.json')),'actual_wire_audit_sha256':H(z.read('results/independent-actual-v25-wire-close-audit.json'))}
def audit(records,blobs):
 result={'schema':'vc-actual-independent-merged-count-stage-ash-native-only/1','actual_prior_pck_sha256':PCK,'actual_candidate_source_sha256':SHAS,'actual_merged_native_ash_current_scope':True,'public':False,'native_only':True,'actual_webgpu':False,'artifacts':{}}
 for p,b in zip(records,blobs):
  arm=p['arm'];assert len(b)==p['bytes'] and H(b)==p['sha256'];z=zipfile.ZipFile(io.BytesIO(b))
  assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
  m,w,k=[J(z.read(x)) for x in ('artifact-meta.json','run-meta.json','job-meta.json')]
  assert m['id']==17922932720 and m['digest']=='sha256:3cf162d3022ba93388b3678d25a7476c02bf78550a0cefd90998d5ef9f87e5e0' and m['workflow_run']['id']==w['id']==k['run_id']==51976130654 and k['id']==160701793193 and w['conclusion']==k['conclusion']=='success'
  q={'actual_independent_native_scope_pass':True,'actual_job_conclusion':'success','actual_artifact_bytes':p['bytes'],'actual_artifact_sha256':p['sha256'],'actual_run_id':p['run'],'actual_job_id':p['job'],'actual_artifact_id':p['id'],'actual_activation':p['activation'],'metadata':p,'member_sha256':{n:H(z.read(n)) for n in sorted(z.namelist())}}
  if arm=='count':
   rows=[]
   fields=('map_metrics','actual_fog','actual_normalized_opening_sha256','actual_model_opening_sha256','actual_normalized_deck_sha256','actual_model_deck_sha256')
   for n in (2,4,6):
    paths=[f'{v}/{n}/receipt.json' for v in ('baseline','candidate')]
    x,y=(J(z.read(t)) for t in paths)
    assert x['schema']==y['schema']=='vc-r724-count-profile-native-headless-compare/1'
    for var,r in zip(('baseline','candidate'),(x,y)):
     actual_log(z,f'{var}/{n}/actual')
     assert r['native_only'] and not r['public'] and not r['webgpu_rendered'] and not r['failures'] and r['result']['actual_count']==n and r['result']['candidate']==(var=='candidate') and r['result']['actual_contextual_presentation_command']
    assert all(x['result'][k]==y['result'][k] for k in fields)
    t=y['result']['actual_ash_count_scope'];assert t['count']==n and t['default_absent'] and t['restored_absent'] and t['actual_other_count_wire_exact'] and t['explicit_field']==(n==4) and t['actual_opening_hidden_rows']==0
    packets=[]
    for ar in t['samples']:
     raw=z.read(f'candidate/{n}/actual-ash-count-'+ar['kind']+'.json');assert H(raw)==ar['sha256'] and len(raw)<=2097152;packets.append(J(raw))
    assert len(packets)==3 and [p['sequence'] for p in packets]==[1,2,3] and 'ash_settlement_authority' not in packets[0] and 'ash_settlement_authority' not in packets[2]
    assert ('ash_settlement_authority' in packets[1])==(n==4)
    if n==4:assert packets[1]['ash_settlement_authority']=={'schema':'vc-current-ash-settlement-authority/1','eligible':True,'rows':[],'actual_full_current_only':True,'no_new_model_geometry':True,'public':False}
    assert norm(packets[0])==norm(packets[1])==norm(packets[2])
    rows.append({'actual_ash_four_only_field_and_other_count_wire_exact':True,'count':n,'before_receipt':H(z.read(paths[0])),'after_receipt':H(z.read(paths[1])),'native_checks_before':x['checks'],'native_checks_after':y['checks'],'ordinary_model_opening_deck_parity':True,'private_count_scope_candidate_only':True})
   assert J(z.read('parity-audit.json'))=={'actual_native_parity':True,'public':False,'rows':rows,'webgpu_gameplay':False}
   q['actual_native_parity_rows']=rows
  elif arm.startswith('ash'):
   seat=int(arm[-1]);q['actual_scope']=ash_audit(z,seat)
  else:
   actual_log(z,'parser');actual_log(z,'native/actual');assert 'VC_MULTI_EXACT_PARSER_OK' in z.read('parser.log').decode()
   pns=J(z.read('source-pins.json'));assert pns['actual_pck_sha256']==PCK and all(pns['research_sources'][n]==h for n,h in SHAS.items()) and pns['actual_packed_resources']['.godot/uid_cache.bin']['sha256']=='d9e674c782804223a81c0fe1afd8efd99223906dc1bd87650d56f47621baed23'
   assert pns['research_sources']['qa-multi-current-visible-construction.gd']==('0c24a65d5c4e095483c35e01776dfa431bdced7576d8584ce38cb071122ab29c' if arm=='four' else '1ea47f2cae9b978af5c34b4ea802e27cd899c9956432c982e9ba182d9e51f95b')
   receipt=J(z.read('native/receipt.json'));assert receipt['actual_bridge_source_sha256']==SHAS[B] and receipt['native_only'] and not receipt['actual_webgpu'] and not receipt['public'] and not receipt['failures'] and receipt['actual_storage_unchanged'] and receipt['actual_original_model_unmodified']
   fees={'housing':[0,45,0],'barracks':[0,70,0],'stable':[0,84,0],'market':[0,90,25]} if arm=='four' else {'barracks':[0,70,0],'storehouse':[0,65,10]}
   combos=set();points=[]
   for row in receipt['stage_rows']:
    raw=z.read('native/'+row['file']);assert H(raw)==row['sha256'];d=J(raw)
    assert all(d[k]==row[k] for k in ['kind','role','id','done','tick']) and d['actual_full_current'] and d['actual_native_factory_diagnostic'] and d['site_wire']['footprint']==d['actual_occupied_cells'] and len(set(map(tuple,d['actual_occupied_cells'])))==len(d['actual_occupied_cells'])
    wire=d['site_wire'];assert 'construction_stage' not in wire
    if d['done']:assert 'construction_art_pose' not in wire
    else:
     pose=wire['construction_art_pose'];assert pose['schema']=='vc-current-native-site-construction-presentation/2' and pose['site_id']==d['id'] and pose['actual_kind']==d['kind'] and pose['actual_owner']==d['owner'] and pose['actual_team']==d['team'] and pose['native_footprint_cells']==len(d['actual_occupied_cells']) and 'layers' not in pose and 'status' not in pose
     assert d['actual_visible_geometry_nodes'] and all(n['actual_geometry_complete'] and n['render_visible_mesh'] for n in d['actual_visible_geometry_nodes']) and pose['native_layer_triangles']==[n['triangles'] for n in d['actual_visible_geometry_nodes']]
    combos.add((d['kind'],d['role'],d['done']));points.append([row[k] for k in ('kind','role','done','id','tick','sha256')])
   expected={(kind,role,done) for kind in fees for role in ('own','ally','enemy') for done in (False,True)};assert combos==expected and len(points)==len(expected)
   orders=[a for a in receipt['actual_controlled_orders'] if a['kind'] in fees]
   assert len(orders)==len(fees)*4 and {(a['kind'],a['seat']) for a in orders}=={(kind,s) for kind in fees for s in range(4)}
   assert all(a['accepted'] and [x-y for x,y in zip(a['pre_bank'],a['post_bank'])]==fees[a['kind']] for a in orders)
   samples=receipt['actual_v2_wire_samples'];assert samples and all(x['native_v1_v2_v1_read_only'] and x['native_v1_before_sha256']==x['native_v1_after_sha256'] and x['native_v1_authority_sha256']==x['native_v2_authority_sha256'] and 0<x['old_bytes']<=2097152 and 0<x['v2_bytes']<=2097152 for x in samples)
   assert receipt['actual_positive_v2_rows']==len(expected)//2 and receipt['actual_default_v1_barracks_rows']==1
   q['actual_scope']={'actual_checks':receipt['checks'],'actual_paid_orders':len(orders),'actual_combinations':sorted(combos),'actual_default_v1_parity':True,'actual_v2_max_bytes':max(x['v2_bytes'] for x in samples),'actual_v1_max_bytes':max(x['old_bytes'] for x in samples),'actual_v2_samples':len(samples)}
   a=J(z.read('native/independent-native-scope.json'));assert a['actual_complete'] and a['actual_covered_combinations']==len(combos) and a['actual_scope_rows']==points and a['actual_paid_orders']==len(orders) and a['receipt_sha256']==H(z.read('native/receipt.json')) and not a['actual_failures'] and not a['actual_strict_log_errors'] and a['actual_v2_max_bytes']==q['actual_scope']['actual_v2_max_bytes'] and a['actual_v1_max_bytes']==q['actual_scope']['actual_v1_max_bytes']
  result['artifacts'][arm]=q
 assert set(result['artifacts'])=={'count','four','warehouse','ash2','ash3'}
 result.update(actual_merged_native_default_timber4_parity=True,actual_merged_native_count2_pass=True,actual_merged_native_count6_pass=True,actual_merged_native_stage_wire_five_roles=True)
 return result
def fetch(root):
 out=[]
 for p in RECORDS:
  def gh(path):return J(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path]))
  a=gh(f"actions/artifacts/{p['id']}");w=gh(f"actions/runs/{p['run']}");j=gh(f"actions/jobs/{p['job']}")
  assert a['id']==p['id'] and a['name']==p['name'] and a['size_in_bytes']==p['bytes'] and a['digest']=='sha256:'+p['sha256'] and not a['expired']
  assert a['workflow_run']['id']==w['id']==j['run_id']==p['run'] and a['workflow_run']['head_sha']==w['head_sha']==p['activation'] and j['id']==p['job'] and j['name']==p['job_name'] and w['status']==j['status']=='completed' and j['conclusion']=='success' and w['conclusion']==('failure' if p['run']==51985791216 else 'success')
  url=f"https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/{p['id']}/zip"
  b=subprocess.check_output(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-time','180','--max-filesize',str(p['bytes']),'-H','Authorization: Bearer '+os.environ['GH_TOKEN'],url]);out.append(b)
 return out
if __name__=='__main__':
 d,r=map(Path,sys.argv[1:]);a=audit(RECORDS,fetch(r));raw=C(a);assert raw==(d/'actual-count-stage-ash-independent-audit.json').read_bytes();(r/'actual-count-stage-ash-independent-audit.json').write_bytes(raw)
