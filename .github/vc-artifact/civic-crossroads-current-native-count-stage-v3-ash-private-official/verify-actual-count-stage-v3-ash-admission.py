#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,io,zipfile,re,subprocess,sys,os
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda b:json.loads(b)
C=lambda x:(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
RECORDS=json.loads("[{\"arm\":\"four\",\"id\":17928310258,\"name\":\"civic-crossroads-actual-native-717-stage-source-art-v3-work-milestones-four-private-not-public\",\"bytes\":1052257,\"sha256\":\"3dfec02e20fe63121307601f1b68b9d8592f16bd2a31774d8f99f59d25230694\",\"run\":51988625435,\"job\":160741429650,\"job_name\":\"stage-v3 (four)\",\"activation\":\"285e0a903a631667c5b915454fd3ec65f597a65f\"},{\"arm\":\"ash3\",\"id\":17928101142,\"name\":\"actual-private-merged-native-ash-seat-3-not-public\",\"bytes\":10619296,\"sha256\":\"38fabd4f906a751dbc40a32a497acd5d33f40a0c228443600d16834adf88163a\",\"run\":51988625435,\"job\":160741429553,\"job_name\":\"ash (3)\",\"activation\":\"285e0a903a631667c5b915454fd3ec65f597a65f\"},{\"arm\":\"warehouse\",\"id\":17928081300,\"name\":\"civic-crossroads-actual-native-717-stage-source-art-v3-work-milestones-warehouse-private-not-public\",\"bytes\":668634,\"sha256\":\"d3108234f3be9574592fa5e701332eead1d4117ccc249f4856631bac531bda5b\",\"run\":51988625435,\"job\":160741429255,\"job_name\":\"stage-v3 (warehouse)\",\"activation\":\"285e0a903a631667c5b915454fd3ec65f597a65f\"},{\"arm\":\"ash2\",\"id\":17928065864,\"name\":\"actual-private-merged-native-ash-seat-2-not-public\",\"bytes\":10586008,\"sha256\":\"8f2f321358a864564ed7737843fd29d1604500a8f5108944c29c2c3981dd26d1\",\"run\":51988625435,\"job\":160741429746,\"job_name\":\"ash (2)\",\"activation\":\"285e0a903a631667c5b915454fd3ec65f597a65f\"},{\"arm\":\"count\",\"id\":17926804310,\"name\":\"actual-private-merged-native-count-parity-not-public\",\"bytes\":418269,\"sha256\":\"de31a5333814422765d05c3e15743d93d535bc8681123e3fd2a263a8a681cb2c\",\"run\":51988625435,\"job\":160741429603,\"job_name\":\"count\",\"activation\":\"285e0a903a631667c5b915454fd3ec65f597a65f\"}]")
B='frontier_v21_crossroads_webgpu_bridge.gd';L='frontier_v15_civic_crossroads_product_landscape_view.gd'
SHAS={B:'84d58081b9a1119ec6098853e47e4710d9b919dbeb3abf1dfecd8a83ca597394',L:'adbed294e78e6dc6e03bb688add930e99dc81fe6f73da5021a9182002da56c75','frontier_v25_current_ash_settlement_authority.gd':'926c914c6b6138a559412cf6c586f63fc935821b151d0843662e4c37708de62d'}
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
def stage_v3(z,arm):
 import base64
 actual_log(z,'parser');actual_log(z,'native/actual')
 assert 'VC_MULTI_EXACT_PARSER_OK' in z.read('parser.log').decode()
 p=J(z.read('source-pins.json'));assert p['actual_pck_sha256']==PCK and all(p['research_sources'][n]==h for n,h in SHAS.items())
 r=J(z.read('native/receipt.json'));a=J(z.read('native/independent-native-scope.json'))
 assert r['actual_bridge_source_sha256']==SHAS[B] and r['native_only'] and not r['actual_webgpu'] and not r['public'] and not r['failures'] and r['actual_storage_unchanged'] and r['actual_original_model_unmodified']
 assert r['schema']==('vc-actual-native-v3-current-work-milestones-four/1' if arm=='four' else 'vc-actual-native-v3-current-work-milestones-warehouse/1')
 fees={'housing':[0,45,0],'barracks':[0,70,0],'stable':[0,84,0],'market':[0,90,25]} if arm=='four' else {'barracks':[0,70,0],'storehouse':[0,65,10]}
 totals={'housing':120,'barracks':190,'stable':230,'market':220,'storehouse':180}
 expected={(k,role,phase)for k in fees for role in ('own','ally','enemy')for phase in range(5)}
 details=[];pairs=set();source={}
 def terrain(q):
  t=q['terrain'];assert t['radius']==128 and t['width']==257 and not t['hex']
  p=[base64.b64decode(t[k+'_b64'],validate=True)for k in ('current','explored','known_terrain')];assert all(len(x)==257**2 for x in p);return p
 def current(t,c):
  x,y=c;i=(y+128)*257+x+128;assert max(abs(x),abs(y))<128
  return t[0][i]>0 and t[1][i]>0 and t[2][i] in (1,2,3)
 for row in r['stage_rows']:
  name=row['file'];raw=z.read('native/'+name);assert H(raw)==row['sha256'];d=J(raw);assert all(d[k]==row[k]for k in ('kind','role','id','done','phase','tick')) and d['actual_full_current'] and d['actual_native_factory_diagnostic']
  site=d['site_wire'];assert site['footprint']==d['actual_occupied_cells'] and len(d['actual_occupied_cells'])==len(set(map(tuple,d['actual_occupied_cells'])))
  w=d['actual_native_model_work'];total=totals[d['kind']];assert w['total']==total and w['worked']+w['remaining']==total and abs(w['raw_remaining']-w['remaining']/10)<1e-5
  phase=4 if d['done'] else 0 if w['worked']*100<18*total else 1 if w['worked']*100<42*total else 2 if w['worked']*100<72*total else 3
  assert phase==d['phase']==w['phase'] and d['done']==(w['remaining']==0) and 'construction_stage' not in site
  if d['done']:assert 'construction_art_pose' not in site
  else:
   pose=site['construction_art_pose'];assert pose['schema']=='vc-current-native-site-construction-presentation/2' and pose['site_id']==d['id'] and pose['actual_kind']==d['kind'] and pose['actual_owner']==d['owner'] and pose['actual_team']==d['team'] and pose['native_footprint_cells']==len(d['actual_occupied_cells'])
   assert 'layers' not in pose and 'status' not in pose and d['actual_visible_geometry_nodes'] and all(n['actual_geometry_complete'] and n['render_visible_mesh']for n in d['actual_visible_geometry_nodes'])
   assert pose['native_layer_triangles']==[n['triangles']for n in d['actual_visible_geometry_nodes']] and pose['construction_progress']=={'schema':'vc-current-native-construction-progress/1','basis':'actual_paid_work_milestone','phase':phase,'phase_count':4}
  key=(d['kind'],d['role'],phase);assert key not in pairs;pairs.add(key);source[key]=d;details.append([row[k]for k in ('kind','role','phase','id','tick','sha256')])
 assert pairs==expected and a['actual_scope_rows']==details
 orders=[x for x in r['actual_controlled_orders'] if x['kind'] in fees];assert len(orders)==4*len(fees) and {(x['kind'],x['seat'])for x in orders}=={(k,s)for k in fees for s in range(4)}
 assert all(x['accepted'] and [a-b for a,b in zip(x['pre_bank'],x['post_bank'])]==fees[x['kind']] for x in orders)
 samples=r['actual_v2_wire_samples'];assert samples and all(x['actual_merged_ash_v3_orthogonal'] and x['actual_v3_ash_off_sha256']==x['actual_v3_ash_on_stripped_sha256']==x['actual_v3_ash_restored_sha256'] and x['native_v2_before_sha256']==x['native_v2_after_sha256']==x['native_v3_without_progress_sha256'] and x['native_v1_v2_v1_read_only'] and x['native_v1_before_sha256']==x['native_v1_after_sha256'] and x['native_v1_authority_sha256']==x['native_v2_authority_sha256'] and all(0<x[n]<=2097152 for n in ('old_bytes','v2_bytes','actual_v3_bytes'))for x in samples)
 assert r['actual_positive_v2_rows']==12*len(fees) and r['actual_default_v1_barracks_rows']==4
 hist=r['actual_native_work_histories'];assert len(hist)==4*len(fees) and {(x['kind'],x['owner'])for x in hist}=={(k,s)for k in fees for s in range(4)} and any(x['wait_ticks']>0 for x in hist)
 assert all(x['total']==x['work_ticks']==totals[x['kind']] and x['wait_ticks']>=0 and x['complete_tick']==x['paid_tick']+x['total']+x['wait_ticks'] and sorted(map(int,x['phase_ticks']))==list(range(5))for x in hist)
 full=r['actual_full_current_packets'];assert len(full)==5*len(fees) and {(x['kind'],x['phase'])for x in full}=={(k,f)for k in fees for f in range(5)}
 for x in full:
  raw=z.read('native/'+x['file']);assert len(raw)==x['bytes'] and 0<len(raw)<=2097152 and H(raw)==x['sha256'] and x['actual_native_camera_unchanged'] and x['actual_native_camera_center_in_view']
  q=J(raw);assert q['active'] and q['lineage']==3 and q['seat']==0 and all(q[k]==x[k]for k in ('session','tick','sequence'))
  d=source[(x['kind'],'own',x['phase'])];assert d['id']==x['id'] and d['tick']==x['tick'] and [p for p in q['sites']if p['id']==x['id']]==[d['site_wire']]
  t=terrain(q);assert all(current(t,c)for c in d['site_wire']['footprint'])
  if x['phase']<4:assert not d['site_wire']['construction_art_pose']['native_halted']
 orth=r['actual_merged_simultaneous'];packets=[]
 for k in ('off','on','restored'):
  raw=z.read('native/actual-orthogonal-v3-ash-'+k+'.json');assert H(raw)==orth[k] and len(raw)<=2097152;packets.append(J(raw))
 off,on,rest=packets;assert 'ash_settlement_authority' not in off and 'ash_settlement_authority' not in rest and norm(off)==norm(on)==norm(rest)
 assert on['sequence']==off['sequence']+1 and rest['sequence']==on['sequence']+1 and off['tick']==on['tick']==rest['tick']==orth['tick'] and off['session']==on['session']==rest['session']
 rows=on['ash_settlement_authority']['rows'];assert len(rows)==orth['ash_rows']>0 and any(not x['done'] and 'construction_progress' in x.get('construction_art_pose',{})for x in off['sites'])
 t=terrain(on)
 for h in rows:
  assert h['team']==1 and h['complete'] and len(set(map(tuple,h['cells'])))=={'town_center':81,'housing':9,'barracks':21,'market':21}[h['kind']] and all(current(t,c)for c in h['cells'])
 assert a['actual_complete'] and not a['actual_failures'] and not a['actual_strict_log_errors'] and a['receipt_sha256']==H(z.read('native/receipt.json')) and a['actual_covered_combinations']==len(expected) and a['actual_paid_orders']==len(orders) and a['actual_full_current_packets']==full and a['actual_native_work_histories']==hist and a['actual_v3_and_ash_simultaneous_current_raw_packet']==orth
 return {'actual_checks':r['checks'],'actual_paid_orders':len(orders),'actual_work_phase_combinations':len(pairs),'actual_full_current_packets':len(full),'actual_simultaneous_v3_ash_current':True,'actual_v3_max_bytes':max(x['actual_v3_bytes']for x in samples),'actual_v1_max_bytes':max(x['old_bytes']for x in samples),'actual_v2_max_bytes':max(x['v2_bytes']for x in samples),'actual_work_progress_history_count':len(hist),'actual_receipt_sha256':H(z.read('native/receipt.json')),'actual_independent_native_scope_sha256':H(z.read('native/independent-native-scope.json'))}
def audit(records,blobs):
 result={'schema':'vc-actual-independent-merged-count-stage-v3-ash-native-only/1','actual_prior_pck_sha256':PCK,'actual_candidate_source_sha256':SHAS,'actual_merged_native_ash_current_scope':True,'public':False,'native_only':True,'actual_webgpu':False,'artifacts':{}}
 for p,b in zip(records,blobs):
  arm=p['arm'];assert len(b)==p['bytes'] and H(b)==p['sha256'];z=zipfile.ZipFile(io.BytesIO(b))
  assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
  m,w,k=[J(z.read(x)) for x in ('artifact-meta.json','run-meta.json','job-meta.json')]
  assert m['id']==17922932720 and m['digest']=='sha256:3cf162d3022ba93388b3678d25a7476c02bf78550a0cefd90998d5ef9f87e5e0' and m['workflow_run']['id']==w['id']==k['run_id']==51976130654 and k['id']==160701793193 and w['conclusion']==k['conclusion']=='success'
  q={'actual_independent_native_scope_pass':True,'actual_job_conclusion':'success','actual_artifact_bytes':p['bytes'],'actual_artifact_sha256':p['sha256'],'actual_run_id':p['run'],'actual_job_id':p['job'],'actual_artifact_id':p['id'],'actual_activation':p['activation'],'metadata':p,'member_sha256_manifest':H(C({n:H(z.read(n)) for n in sorted(z.namelist())})),'archive_member_count':len(z.namelist())}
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
   q['actual_scope']=stage_v3(z,arm)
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
  assert a['workflow_run']['id']==w['id']==j['run_id']==p['run'] and a['workflow_run']['head_sha']==w['head_sha']==p['activation'] and j['id']==p['job'] and j['name']==p['job_name'] and w['status']==j['status']=='completed' and j['conclusion']=='success' and w['conclusion']=='success'
  url=f"https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/{p['id']}/zip"
  b=subprocess.check_output(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-time','180','--max-filesize',str(p['bytes']),'-H','Authorization: Bearer '+os.environ['GH_TOKEN'],url]);out.append(b)
 return out
if __name__=='__main__':
 d,r=map(Path,sys.argv[1:]);a=audit(RECORDS,fetch(r));raw=C(a);assert raw==(d/'actual-count-stage-v3-ash-independent-audit.json').read_bytes();(r/'actual-count-stage-v3-ash-independent-audit.json').write_bytes(raw)
