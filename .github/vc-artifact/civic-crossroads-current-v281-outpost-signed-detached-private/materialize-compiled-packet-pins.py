# Fail-closed actual compiled native ordinary-route packet artifact materializer.
from pathlib import Path
import hashlib,json,base64,re,sys,shutil
D,O,Out=map(Path,sys.argv[1:]);assert not Out.exists()
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)}
J=lambda p:json.loads(p.read_bytes());dump=lambda x:(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
pin=J(D/'official-v281-pin.json');assert pin['actual_independent_artifact_pass'] and not pin['actual_browser_qualified'] and not pin['public']
assert R((O/'official.pck').read_bytes())==pin['pack']
proof={}
for mode,n in [('wire',120),('camera',131)]:
 d=O/mode;r=J(d/'receipt.json')
 assert r['checks']==n and r['failures']==[] and r['native_only'] and not r['webgpu_rendered'] and not r['public'] and r['arm']=='4' and r['lineage']==3
 assert (d/'actual.exit').read_text().strip()=='0' and not re.search(r'(^|\s)(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)',(d/'actual.log').read_text(),re.M)
 a=r['result'];assert a['actual_outpost_all_role_current_authority'] and a['actual_tick181_neutral_outpost_native_hidden'] and all(x['accepted'] is True for x in a['actual_route']) and [x['target']for x in a['actual_route']]==[[49,4],[43,-2],[35,0],[27,0],[19,0]]
 assert all(x['actual_bridge_default_off_on_off_exact'] for x in a['actual_stock43_samples'])
 proof[mode]={'receipt':R((d/'receipt.json').read_bytes()),'log':R((d/'actual.log').read_bytes()),'checks':n}
 if mode=='camera':assert a['actual_close_camera']['orthographic_size']==12
rows={};data={};cams=[]
for mode,ts in [('wire',(175,181,183,186)),('camera',(181,183))]:
 for tick in ts:
  label=str(tick)+('-camera' if mode=='camera' else '')
  name=f'actual-r281-{mode}-tick{tick}-on.json';b=(O/mode/name).read_bytes();s=json.loads(b)
  assert s['active'] and s['lineage']==3 and s['seat']==0 and s['tick']==tick and s['terrain']['radius']==128 and s['terrain']['width']==257 and not s['terrain']['hex']
  t=s['terrain'];cur=base64.b64decode(t['current_b64'],validate=True);ex=base64.b64decode(t['explored_b64'],validate=True);known=base64.b64decode(t['known_terrain_b64'],validate=True);assert len(cur)==len(ex)==len(known)==257**2
  a=s['outpost_stock_presentation'];assert a['schema']=='vc-r281-current-outpost-stock-presentation/1' and a['valid'] and a['eligible'] and not a['public']
  by={q['id']:q for q in a['rows']};assert len(by)==len(a['rows'])
  for id,q in by.items():
   raw=next(x for x in s['stocks']if x['id']==id);assert all(q[k]==raw[k]for k in ('id','kind','owner','left','cell'))
   for c in q['actual_current_support_cells']+[q['cell']]:
    i=(c[1]+128)*257+c[0]+128;assert cur[i] and ex[i] and known[i] in (1,2,3)
  for k,n,m in [(46,6,8),(47,4,5),(48,5,8)]:
   q=by[k];assert q['state']=='native_owned_current_partial' and q['native_marker_visible'] and not q['actual_support_full_current'] and len(q['actual_current_support_cells'])==n and q['actual_support_cell_count']==m
  if tick==175:assert set(by)=={46,47,48}
  elif tick==181:
   assert all(by[k]['state']=='native_neutral_hidden' and by[k]['owner']==-1 and not by[k]['native_marker_visible'] and not by[k]['actual_current_support_cells'] for k in (40,43,44))
  else:
   assert all(by[k]['state']=='native_owned_current_full' and by[k]['owner']==2 and by[k]['native_marker_visible'] and by[k]['actual_support_full_current'] and len(by[k]['actual_current_support_cells'])==n for k,n in ((40,8),(43,5),(44,8)))
  if mode=='camera':
   assert s['view']['orthographic_size']==12;cams.append(s['view'])
   assert abs(s['view']['focus'][0]-1.7)<.001 and abs(s['view']['focus'][2]-1.7)<.001
  rows[label]={'file':name,'tick':tick,**R(b)};data[name]=b
assert cams[0]==cams[1]
order=['175','181','183','186','181-camera','183-camera']
assert set(rows)==set(order)
manifest={'schema':'vc-r281-compiled-native-detached-packet-pins/1','actual_compiled_native_packet_pass':True,'actual_compiled_native_pck':pin['pack'],'actual_compiled_native_official_pin_sha256':H((D/'official-v281-pin.json').read_bytes()),'actual_native_wire_proof':proof,'actual_same_real_12m_native_camera':True,'actual_camera_pair_origin':'ordinary_native_camera_command','packet_rows':rows,'order':order,'public':False,'live':False}
Out.mkdir()
for k,b in data.items():(Out/k).write_bytes(b)
for mode in ('wire','camera'):
 for k in ('receipt.json','actual.log','actual.exit'):shutil.copyfile(O/mode/k,Out/(mode+'-'+k))
(Out/'packet-pins.json').write_bytes(dump(manifest))
print(H((Out/'packet-pins.json').read_bytes()),len(rows),'actual compiled native packet-only')
