#!/usr/bin/env python3
"""Independent exact actual raw native Ash source admission (no GPU claim)."""
from pathlib import Path
import base64,hashlib,json,math,struct,sys,zlib,binascii
D,P=map(Path,sys.argv[1:3]);seat=int(sys.argv[3]);J=lambda p:json.loads(p.read_bytes());H=lambda b:hashlib.sha256(b).hexdigest()
def read(p,sha=None,size=None):
 b=p.read_bytes()
 if sha is not None:assert H(b)==sha,(str(p),'sha',H(b),sha)
 if size is not None:assert len(b)==size,(str(p),'size')
 return b
pin=J(P);receipt=J(D/'receipt.json');m=J(D/'actual-ash-source-matrix.json')
assert seat in (2,3) and (D/'actual.exit').read_text().strip()=='0' and J(D/'actual-strict-cleanup-log.json')['strict_no_cleanup_or_script_errors']
assert not receipt['failures'] and receipt['native_only'] and not receipt['webgpu_rendered'] and not receipt['actual_product_scenario'] and not m['errors'] and m['native_target_seat']==seat and m['actual_controlled_native_not_live_browser']
assert m['actual_market_paid_current'] and m['schema']=='vc-actual-ash-settlement-source-matrix/1' and not m['actual_render_material_qualified'] and not m['public']
assert receipt['actual_ash_source_matrix']==m and receipt['actual_ash_captured']==m['actual_captured']
assert receipt['paid_facts']['ticks']==350 and receipt['paid_facts']['actual_no_AI_before_opening'] and not receipt['paid_facts']['failure']
fees={'housing':[0,45,0],'barracks':[0,70,0],'market':[0,90,25]}
# Native paid source controller is exact; confirm independently every fee
# using actual accepted orders and before/after, not assumed bank.
def delta(x):return [a-b for a,b in zip(x['pre_bank'],x['post_bank'])]
for r in receipt['market_facts']['age_orders']:assert r['accepted'] and delta(r)==[80,60,30] and r['ready_tick']==r['tick']+180
assert len(receipt['market_facts']['age_orders'])==4 and receipt['market_facts']['tick']==751
orders=receipt['market_facts']['orders']
for kind in ['housing','barracks','market']:
 q=[r for r in orders if r['kind']==kind]
 assert len(q)==4 and {x['seat'] for x in q}=={0,1,2,3}
 for r in q:
  assert r['accepted'] and str(r['site']) in receipt['market_facts']['completion'] and receipt['market_facts']['completion'][str(r['site'])]>=r['tick']
  assert delta(r)==fees[kind]
for r in receipt['market_facts']['accounting']:assert r['bank']==r['expected'] and r['age']==2 and r['market_count']==1
for r in receipt['advanced_facts']['actual_accounting']:assert r['expected']==r['actual']
assert len(receipt['advanced_facts']['actual_horse_ids'])==4 and m['actual_scout_orders'] and all(x['accepted'] for x in m['actual_scout_orders'])
for nm in pin['actual_notice_paths']:
 p=pin['actual_packed_resources'][nm];read(D/'native-notices'/nm.replace('/','__'),p['sha256'],p['bytes'])
def decode_png(b):
 assert b[:8]==b'\x89PNG\r\n\x1a\n';off=8;parts=[];hdr=None
 while off<len(b):
  l=struct.unpack_from('>I',b,off)[0];typ=b[off+4:off+8];x=b[off+8:off+8+l];crc=struct.unpack_from('>I',b,off+8+l)[0];assert binascii.crc32(typ+x)&0xffffffff==crc
  off+=12+l
  if typ==b'IHDR':hdr=struct.unpack('>IIBBBBB',x)
  elif typ==b'IDAT':parts.append(x)
  elif typ==b'IEND':break
 w,h,depth,ct,comp,filt,inter=hdr;assert depth==8 and ct in (0,2,4,6) and comp==filt==inter==0
 n={0:1,2:3,4:2,6:4}[ct];raw=zlib.decompress(b''.join(parts));assert len(raw)==h*(w*n+1)
 prior=bytearray(w*n);out=bytearray()
 def paeth(a,b,c):
  p=a+b-c;pa,pb,pc=abs(p-a),abs(p-b),abs(p-c)
  return a if pa<=pb and pa<=pc else b if pb<=pc else c
 for y in range(h):
  f=raw[y*(w*n+1)];row=bytearray(raw[y*(w*n+1)+1:(y+1)*(w*n+1)]);assert f in range(5)
  for i in range(len(row)):
   a=row[i-n] if i>=n else 0;c=prior[i-n] if i>=n else 0;k=prior[i]
   row[i]=(row[i]+(0 if f==0 else a if f==1 else k if f==2 else (a+k)//2 if f==3 else paeth(a,k,c)))&255
  for i in range(0,len(row),n):
   if ct==6:out.extend(row[i:i+4])
   elif ct==2:out.extend(row[i:i+3]);out.append(255)
   elif ct==0:out.extend((row[i],row[i],row[i],255))
   else:out.extend((row[i],row[i],row[i],row[i+1]))
  prior=row
 return w,h,bytes(out)
for k,t in m['exact_dedup_texture_files'].items():
 b=read(D/t['file'],t['sha256'],t['bytes']);w,h,rgba=decode_png(b);assert (w,h)==(t['width'],t['height']) and H(rgba)==t['actual_top_rgba8_sha256'] and k==str(w)+'x'+str(h)+'-'+H(rgba)
assert sum(t['bytes']for t in m['exact_dedup_texture_files'].values())==m['actual_unique_texture_bytes']<=20000000
for k,t in m['exact_shader_source_files'].items():assert k==t['sha256'];read(D/t['file'],k)
def current(t,c):
 x,z=c;n=t['radius'];i=(z+n)*t['width']+x+n
 return max(abs(x),abs(z))<n and t['current'][i]>0 and t['explored'][i]>0 and t['known'][i] in (1,2,3)
def inside(poly,x,z):
 h=.425;q=((x-h,z-h),(x+h,z-h),(x+h,z+h),(x-h,z+h));axes=[(1,0),(0,1)]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  dx,dz=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dz)
  if L>1e-12:axes.append((-dz/L,dx/L))
 a,b,c=poly;degenerate=abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))<1e-10
 for u,v in axes:
  A=[p[0]*u+p[1]*v for p in poly];B=[p[0]*u+p[1]*v for p in q];eps=1e-8
  separated=(max(A)<min(B)-eps or max(B)<min(A)-eps) if degenerate else (max(A)<min(B)+eps or max(B)<min(A)+eps)
  if separated:return False
 return True
def transform(L,p,pose):
 x,y,z=p;v=[L[0]*x+L[4]*y+L[8]*z+L[12],L[1]*x+L[5]*y+L[9]*z+L[13],L[2]*x+L[6]*y+L[10]*z+L[14]];c=math.cos(pose['yaw']);s=math.sin(pose['yaw']);a,b,d=pose['world']
 return (a+c*v[0]+s*v[2],b+v[1],d-s*v[0]+c*v[2])
def test_mask(t,mask,points,ix):
 for p in points:
  c=(math.floor(p[0]/.85+.5),math.floor(p[2]/.85+.5));assert c in mask and current(t,c),('actual vertex outside paid current footprint',c)
 for i in range(0,len(ix),3):
  tri=[(points[ix[j]][0],points[ix[j]][2])for j in (i,i+1,i+2)]
  for z in range(math.ceil(min(x[1]for x in tri)/.85-.5),math.floor(max(x[1]for x in tri)/.85+.5)+1):
   for x in range(math.ceil(min(x[0]for x in tri)/.85-.5),math.floor(max(x[0]for x in tri)/.85+.5)+1):
    if inside(tri,x*.85,z*.85):assert (x,z) in mask and current(t,(x,z)),('actual triangle outside full paid current mask',(x,z))
rows=[]
assert len(m['actual_source_geometry_receipts'])==4 and {r['actual_native_row']['kind']for r in m['actual_source_geometry_receipts']}=={'town_center','housing','barracks','market'}
for src in m['actual_source_geometry_receipts']:
 r=src['actual_native_row'];k=r['key'];phase=m['actual_captured'][k];prefix='ash-'+r['kind']+'-'+str(r['id'])
 assert src==J(D/(prefix+'-source.json')) and r['team']==1 and r['complete'] and src['actual_full_native_current_mask'] and src['actual_native_source_only'] and not src['actual_render_material_qualified'] and not src['actual_gameplay_mutation'] and not src['public']
 raw=read(D/(prefix+'-native-packet.json'),phase['actual_packet_sha256']);pkt=json.loads(raw);assert H(raw)==src['actual_packet_sha256'] and pkt['seat']==0 and pkt['lineage']==3 and pkt['tick']==src['actual_native_tick']==phase['tick']
 auth=json.loads(read(D/(prefix+'-native-authority.json'),phase['actual_authority_sha256']));assert auth['eligible'] and auth['actual_full_current_only'] and r in auth['rows']
 w,h,_=decode_png(read(D/(prefix+'-native.png'),phase['actual_native_png_sha256']));assert (w,h)==(844,390)
 t=pkt['terrain'];assert t['hex'] is False and t['radius']==128 and t['width']==257 and abs(t['cell_m']-.85)<1e-6
 for q in ['current','explored','known']:t[q]=base64.b64decode(t[('known_terrain' if q=='known' else q)+'_b64'])
 assert all(len(t[q])==257**2 for q in ['current','explored','known'])
 mask={tuple(c)for c in r['cells']};assert len(mask)=={'town_center':81,'housing':9,'barracks':21,'market':21}[r['kind']] and all(current(t,c)for c in mask)
 rawrow=next(a for a in (pkt['keeps']if r['kind']=='town_center' else pkt['sites'])if a['id']==r['id'])
 assert rawrow['team']==1 and rawrow['cell']==r['cell'] and rawrow['world']==r['pose']['world'] and abs(rawrow['yaw']-r['pose']['yaw'])<1e-6
 if r['kind']=='town_center':assert r['id']==seat and rawrow['alive'] and mask=={(r['cell'][0]+x,r['cell'][1]+z)for x in range(-4,5)for z in range(-4,5)}
 else:assert rawrow['owner']==r['owner']==seat and rawrow['done'] and rawrow['footprint']==r['cells']
 G=read(D/src['actual_geometry_file'],src['actual_geometry_sha256'],src['actual_geometry_bytes']);offsets=[];total=body=ground=shadow=secondary=0;shader_ids=set();source_texture_ids=set()
 def stream(q,integer=False):
  i,n=q['offset'],q['bytes'];assert i%4==0 and n==q['count']*q['components']*4 and 0<=i<i+n<=len(G);b=G[i:i+n];assert H(b)==q['sha256'];offsets.append((i,i+n));v=struct.unpack('<'+('i' if integer else 'f')*(n//4),b);assert integer or all(math.isfinite(x)for x in v);return v
 def surf(x,L,fit):
  S=x['streams'];assert x['source_index_convention']=='godot_clockwise' and S['position']['components']==3 and S['position']['count']==x['vertices'] and S['index']['components']==1
  p=stream(S['position']);ix=stream(S['index'],True);assert len(ix)==3*x['triangles'] and all(0<=j<x['vertices']for j in ix)
  recovery=x.get('actual_native_compressed_shadow')
  if recovery is not None:
   assert set(S)=={'position','index'} and x['source_native_index_present'] and recovery['schema']=='vc-exact-native-compressed-shadow-surface/1'
   assert recovery['native_format_decimal']=='34896613377' and recovery['native_primitive']==3 and recovery['native_array_vertex_was_nil'] is True and recovery['native_vertex_stride']==8
   assert recovery['decoder']=='godot-4.6.3-stable-rendering_server.cpp-compressed-position-only' and recovery['decoder_source_sha256']=='3ad47a2d1f7fd8221ceb30fecc5f0f9501ca46ed43dbc55d2f21c5e50af01f17'
   assert recovery['native_vertex_count']==x['vertices'] and recovery['native_index_count']==len(ix) and recovery['native_index_width']==(2 if x['vertices']<=65536 else 4)
   v=base64.b64decode(recovery['native_vertex_bytes_b64'],validate=True);j=base64.b64decode(recovery['native_index_bytes_b64'],validate=True)
   assert len(v)==8*x['vertices'] and H(v)==recovery['native_vertex_bytes_sha256'] and len(j)==len(ix)*recovery['native_index_width'] and H(j)==recovery['native_index_bytes_sha256']
   assert struct.unpack('<'+('H' if recovery['native_index_width']==2 else 'i')*len(ix),j)==ix
   aabb_pos=recovery['native_surface_aabb_position'];aabb_size=recovery['native_surface_aabb_size']
   assert len(aabb_pos)==len(aabb_size)==3 and all(math.isfinite(v)for v in aabb_pos+aabb_size) and all(v>=0 for v in aabb_size)
   def f32(v):return struct.unpack('<f',struct.pack('<f',v))[0]
   quantized=list(struct.iter_unpack('<4H',v))
   expect=tuple(f32(f32(f32(q[i]/65535.0)*f32(aabb_size[i]))+f32(aabb_pos[i]))for q in quantized for i in range(3))
   assert p==expect,('native compressed source exact decoded float32 mismatch',max(abs(a-b)for a,b in zip(p,expect)))
  for name,y in S.items():
   original=x['actual_attributes'][str(y['source_native_array_slot'])]
   if name=='position' and recovery is not None:
    assert original['present'] is False
    continue
   if name=='index' and not x['source_native_index_present']:assert (not original['present'] or original['count']==0) and ix==tuple(range(x['vertices']))
   else:assert original['present'] and original['actual_bytes_sha256']==y['sha256'] and original['count']==(y['count']*4 if name=='tangent' else y['count'])
  for k,y in S.items():
   if k not in ('position','index'):assert y['count']==x['vertices'] and y['components']=={'normal':3,'tangent':4,'color':4,'uv':2,'uv2':2}[k];stream(y)
  if fit:test_mask(t,mask,[transform(L,p[i:i+3],r['pose'])for i in range(0,len(p),3)],ix)
  return x['triangles']
 for node in src['actual_geometry_source_rows']:
  L=node['source_local_matrix'];assert len(L)==16 and all(math.isfinite(x)for x in L)
  role=node['source_role'];assert role in ('body','ground_effect','shadow_only')
  n=0
  for x in node['surfaces']:
   assert 'actual_native_compressed_shadow' not in x
   n+=surf(x,L,role!='ground_effect')
   assert 'normal' in x['streams']
   md=x['material_capture']
   assert x['source_material_type'] in ('StandardMaterial3D','ShaderMaterial')
   if x['source_material_type']=='ShaderMaterial':
    sh=md['shader_code'];assert sh['sha256'] in m['exact_shader_source_files'];read(D/sh['file'],sh['sha256']);shader_ids.add(sh['sha256'])
    ts=[v['texture'] for v in md['parameters'].values()if 'texture'in v]
   else:
    assert all(k in md['properties']for k in ['albedo_color','roughness','metallic','metallic_specular','normal_enabled','normal_scale','ao_enabled','uv1_scale','uv1_offset','uv1_triplanar','vertex_color_use_as_albedo','vertex_color_is_srgb','cull_mode','transparency','texture_filter']);ts=list(md['textures'].values())
   for y in ts:
    t0=y['exact_top_texture'];assert t0 in m['exact_dedup_texture_files'].values();source_texture_ids.add(t0['sha256'])
  assert n==node['triangles'];total+=n
  if role=='body':body+=n
  elif role=='ground_effect':ground+=n
  else:shadow+=n
  for x in node['actual_native_shadow_mesh_streams']:secondary+=surf(x,L,role!='ground_effect')
 assert total==src['actual_total_triangles'] and body==src['actual_body_triangles'] and ground==src['actual_ground_effect_triangles'] and shadow==src['actual_shadow_only_triangles'] and secondary==src['actual_native_secondary_shadow_triangles']
 q=0
 for a,b in sorted(offsets):assert a==q;q=b
 assert q==len(G)
 rows.append({'key':k,'kind':r['kind'],'actual_native_id':r['id'],'actual_native_tick':pkt['tick'],'actual_packet_sha256':H(raw),'actual_source_geometry_sha256':H(G),'actual_source_geometry_bytes':len(G),'body_triangles':body,'ground_effect_triangles':ground,'native_secondary_shadow_triangles':secondary,'actual_full_body_and_shadow_triangle_sat':True,'actual_shader_sha256s':sorted(shader_ids),'actual_source_texture_count':len(source_texture_ids),'actual_material_gpu_qualified':False})
out={'schema':'vc-independent-actual-ash-source-native-only/1','actual_native_target_seat':seat,'actual_checks':receipt['checks'],'actual_zero_native_errors':True,'actual_paid_market_and_scout_verified':True,'actual_rows':rows,'actual_source_matrix_sha256':H((D/'actual-ash-source-matrix.json').read_bytes()),'actual_source_textures':len(m['exact_dedup_texture_files']),'actual_native_source_qualified':True,'actual_gpu_material_qualification_pending':True,'public':False}
(D/'independent-actual-ash-source-audit.json').write_bytes((json.dumps(out,indent=2,sort_keys=True)+'\n').encode());print(json.dumps(out,sort_keys=True))

# Independent exact default-off/current source-wire witness on actual persistent
# native bridge. Every raw packet is original engine output from its own call.
receipt=J(D/'receipt.json')
assert m['actual_merged_v3_explicit'] is True
samples=receipt['actual_wire_samples']
assert samples==m['actual_wire_samples'] and len(samples)==7
assert {x['tag']for x in samples}=={'home-before-scout','home-after-retreat','partial-centre-current','current-barracks','current-housing','current-town_center','current-market'}
assert m['actual_partial_key']==receipt['actual_partial_key'] and m['actual_retreat_orders']==receipt['actual_retreat_orders'] and len(m['actual_retreat_orders'])>=2
assert all(x['accepted'] and len(x['destination'])==2 for x in m['actual_retreat_orders'])
visible_positive=set();partial_negative=0;prev=0;session=None
def normalized(pkt):
 q=json.loads(json.dumps(pkt));q.pop('sequence');q.pop('ash_settlement_authority',None)
 for x in q['actors']:
  if 'visual' in x and isinstance(x['visual'],dict):x['visual'].pop('phase',None)
 return q
for x in samples:
 tag=x['tag'];offraw=read(D/('wire-'+tag+'-off.json'),x['off_sha256']);onraw=read(D/('wire-'+tag+'-on.json'),x['on_sha256'])
 assert len(offraw)<=2097152 and len(onraw)<=2097152
 off=json.loads(offraw);on=json.loads(onraw);assert 'ash_settlement_authority' not in off and normalized(off)==normalized(on)
 assert off['sequence']==x['off_sequence'] and on['sequence']==x['on_sequence']==off['sequence']+1 and x['off_sequence']>prev and off['session']==on['session']==x['session'] and on['tick']==off['tick']==x['tick']
 if session is None:session=x['session']
 assert x['session']==session
 prev=x['on_sequence']
 assert all('construction_art_pose' not in site for site in on['sites'] if site['done'])
 auth=on['ash_settlement_authority'];assert auth['schema']=='vc-current-ash-settlement-authority/1' and auth['eligible'] and auth['actual_full_current_only'] and auth['no_new_model_geometry'] and not auth['public']
 assert [r['key']for r in auth['rows']]==x['keys'] and len(set(x['keys']))==len(x['keys'])
 terrain=on['terrain'];assert terrain['hex'] is False and terrain['radius']==128 and terrain['width']==257
 for k in ['current','explored','known']:terrain[k]=base64.b64decode(terrain[('known_terrain' if k=='known' else k)+'_b64'])
 for row in auth['rows']:
  kind=row['kind'];assert row['team']==1 and row['complete'] and len(set(map(tuple,row['cells'])))=={'town_center':81,'housing':9,'barracks':21,'market':21}[kind] and all(current(terrain,c)for c in row['cells'])
  pool=on['keeps'] if kind=='town_center' else on['sites'];r=next(v for v in pool if v['id']==row['id']);assert r['team']==1 and r['world']==row['pose']['world'] and r['cell']==row['cell'] and abs(r['yaw']-row['pose']['yaw'])<1e-6
  if kind=='town_center':assert r['alive'] and set(map(tuple,row['cells']))=={(r['cell'][0]+i,r['cell'][1]+j)for i in range(-4,5)for j in range(-4,5)}
  else:assert r['done'] and r['kind']==kind and r['owner']==row['owner'] and r['footprint']==row['cells']
 if tag.startswith('current-'):
  assert x['expected_key'] in x['keys'];visible_positive.add(x['expected_key'])
 if tag in ['home-before-scout','home-after-retreat']:assert not auth['rows']
 if tag=='partial-centre-current':
  missing=x['absent_key'];assert missing==m['actual_partial_key'] and missing not in x['keys'];ty,id=missing.split(':');r=next(v for v in (on['keeps'] if ty=='keep' else on['sites']) if v['id']==int(id));assert r['team']==1 and current(terrain,r['cell'])
  cells=[(r['cell'][0]+i,r['cell'][1]+j)for i in range(-4,5)for j in range(-4,5)] if ty=='keep' else r['footprint']
  assert any(not current(terrain,c) for c in cells);partial_negative+=1
assert visible_positive==set(m['actual_captured']) and partial_negative==1
assert isinstance(m['actual_native_close'],bool)
geometry_pins={'barracks':'8900bbb3ef6810a0b7a28a5a10b4693b34a7c28d6adaa9f7d4b3f91db7d2e257','housing':'549e27bc5c35e9be56c14afe3db958fefd29d42dcd4f79f6d33eb606031db7bd','town_center':'bce8372e808f7ff56e60843bc85970480c63d061c98331f144b5d23319367a81','market':'649626231289afba278fa57faef70509dfdd6fbe56ca29352e7be3b4965b0fb7'}
for row in m['actual_source_geometry_receipts']:
 r=row['actual_native_row'];kind=r['kind'];assert row['actual_geometry_sha256']==geometry_pins[kind]
 pre='ash-'+kind+'-'+str(r['id']);snap=json.loads(read(D/(pre+'-native-packet.json'),row['actual_packet_sha256']))
 assert snap['ash_settlement_authority']['rows'] and r in snap['ash_settlement_authority']['rows']
 v=snap['view'];phase=m['actual_captured'][r['key']];assert v['orthographic_size']==(12 if m['actual_native_close'] else 29) and v['logical_rect']==[0,0,1168,540] and phase['actual_native_close']==m['actual_native_close']
 for order in phase['actual_native_zoom_orders']:assert order['accepted'] and order['tick']==snap['tick'] and abs(order['after']-max(12,order['before']*.5))<1e-4
 if not m['actual_native_close']:assert not phase['actual_native_zoom_orders']
if m['actual_native_close']:assert sum(len(v['actual_native_zoom_orders']) for v in m['actual_captured'].values())>=2
result={'schema':'vc-independent-actual-v25-ash-wire-native-close/1','actual_native_source_qualified':True,'actual_persistent_wire_default_off_parity':True,'actual_four_complete_current_source_keys':sorted(visible_positive),'actual_retreat_and_partial_negative':True,'actual_partial_key':m['actual_partial_key'],'actual_persistent_session':session,'actual_wire_samples':len(samples),'actual_native_camera_size':12 if m['actual_native_close'] else 29,'actual_close_native_authorized':m['actual_native_close'],'actual_source_geometry_identical_to_prior_actual':True,'actual_native_wire_bridge_source_sha256':'84d58081b9a1119ec6098853e47e4710d9b919dbeb3abf1dfecd8a83ca597394','actual_native_source_capture_receipt_sha256':H((D/'actual-ash-source-matrix.json').read_bytes()),'actual_gpu_material_qualified':False,'public':False}
(D/'independent-actual-v25-wire-close-audit.json').write_bytes((json.dumps(result,sort_keys=True,indent=2)+'\n').encode());print(json.dumps(result,sort_keys=True))
