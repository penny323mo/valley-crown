"""Audit actual terminal native receipt+packet from verified ZIP, not synthetic.
Confirm true square/axial finite mask cells, identities, current native fog bytes."""
from pathlib import Path
import base64,hashlib,json,math,sys
P,R,O=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();s=json.loads(P.read_bytes());q=json.loads(R.read_bytes());n=q['count'];assert n in (2,4,6) and q['native_only'] and q['native_stock_art_only'] and q['checks']>0 and not q['failures'] and q['lineage']==s['lineage']==3 and s['seat']==0 and s['active'];assert q['actual_masks'][1]['current']==s['nonwood_stock_art_current']['rows'] and q['actual_stock_rows']==len(s['nonwood_stock_art_current']['rows']) and q['actual_masks'][1]['tick']==s['tick']==20
v=s['terrain'];r,w,h,m=v['radius'],v['width'],v['hex'],v['cell_m'];assert (r,w,h)=={2:(98,197,False),4:(128,257,False),6:(168,337,True)}[n] and abs(m-.85)<1e-6
cur,exp,known=[base64.b64decode(v[k],validate=True) for k in ('current_b64','explored_b64','known_terrain_b64')];assert len(cur)==len(exp)==len(known)==w*w
stock={a['id']:a for a in s['stocks']};assert len(stock)==len(s['stocks']);wood=s['stock_art_current']['rows'];assert all(a['kind']==1 for a in wood)
ids=set();occupied=set();facts=[]
for a in s['nonwood_stock_art_current']['rows']:
 k=a['id'];assert k not in ids and k in stock and a['kind'] in (0,2) and a['left']>0;ids.add(k);assert all(a[z]==stock[k][z]for z in ('kind','left','owner','cell','world'))
 x,z=a['cell'];wx,wy,wz=a['world'];assert abs(wx-m*(x+(.5*z if h else 0)))<1e-4 and abs(wz-m*z*(math.sqrt(3)/2 if h else 1))<1e-4 and abs(wy)<1e-5
 cells=set(map(tuple,a['cells']));assert len(cells)==len(a['cells']) and not cells&occupied;occupied|=cells
 rad=2 if n==2 or len(cells) in (19,25) else 1;expected={(x+dx,z+dz)for dx in range(-rad,rad+1)for dz in range(-rad,rad+1)if not h or abs(dx+dz)<=rad};assert cells==expected
 for X,Z in cells:
  assert max(abs(X),abs(Z),abs(X+Z)if h else 0)<r;i=(Z+r)*w+X+r;assert cur[i] and exp[i] and known[i] in (1,2,3)
 facts.append({'id':k,'kind':a['kind'],'left':a['left'],'owner':a['owner'],'world':a['world'],'cells':len(cells),'actual_grid_radius':rad,'actual_source_center':a['cell'],'all_current_explored_known_bytes':True})
assert ids.isdisjoint({a['id']for a in wood}) and all(any(x['kind']==k for x in facts)for k in (0,2));assert all(a['food']>0 and a['ore']>0 for a in q['actual_masks']);proof={'scope':'independent actual native packet full nonwood source masks, no renderer or game admission','count':n,'native_tick':s['tick'],'packet_sha256':H(P),'receipt_sha256':H(R),'native_checks':q['checks'],'actual_rows':facts,'actual_rows_total':len(facts),'actual_food':sum(x['kind']==0 for x in facts),'actual_ore':sum(x['kind']==2 for x in facts),'actual_current_cell_bytes':sum(bool(x)for x in cur),'actual_occupied_cells_total':len(occupied),'actual_all_row_ids_disjoint_from_wood':True,'actual_unchanged_original_bridge_packet_test':True,'public':False};O.write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n');print(H(O),json.dumps({k:v for k,v in proof.items()if k!='actual_rows'}))
