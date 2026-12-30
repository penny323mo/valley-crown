"""Read-only actual R52 stage and current native-canvas evidence gates.
Synthetic fixtures may exercise these functions; no app mutation."""
import hashlib,json,math,base64
from pathlib import Path
HERE=Path(__file__).resolve().parent
CONTRACT_SHA='6210e56dc7272c80ee494da260e49b1f8f39b57c4ca35ca8a295a2e9406cef5d'
ROUTE='frontier-spacing-r52.html'
READBACK='vc-r51-spacing-four-readback/1'
WIRE='vc-r51-native-spacing-render/1'
PROFILE='vc-r51-spacing-four/1'
GEOMETRY='v15_civic_crossroads_4p_geometry_v1'
MODEL='vc-r50-timber-reserved-contacts/1'
NATIVE_MODEL='v17_civic_crossroads_timber_model_4p_v1'
MODE='fresh_only_codec_unqualified'
HOST='ValleyCrownSpacingRenderBridge'
PACK='dc3fd357a9f68442e288cafac11ab4daf75bae593350ad1f7fa24572938dae00'
MANIFEST='e964def42aede8573c3eb577dfa532cd181e3ef04816024f4fe67fa0152fbe2e'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def exact_stage(root):
 root=Path(root).resolve();f=HERE/'exact-stage-contract.json'
 if sha(f)!=CONTRACT_SHA:raise ValueError('harness contract changed')
 c=json.loads(f.read_text());receipt=root/'stage-receipt.json'
 if root.name!=c['stage_directory'] or sha(receipt)!=c['stage_receipt_sha256']:raise ValueError('actual exact private stage receipt mismatch')
 r=json.loads(receipt.read_text())
 if r.get('verified_at_stage')!=c['verified_at_stage'] or r.get('pack')!=c['pack'] or r.get('native_canvas_required') is not True or r.get('browser') is not False or r.get('private') is not True or r.get('public') is not False or r.get('actual_export') is not True:raise ValueError('wrong actual stage admission')
 if set(x.name for x in root.iterdir())!=set(c['verified_at_stage'])|{'stage-receipt.json'}:raise ValueError('unexpected stage closure')
 for n,row in c['verified_at_stage'].items():
  p=root/n
  if Path(n).name!=n or p.is_symlink() or not p.is_file() or p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']:raise ValueError('actual staged byte mismatch '+n)
 return c
def num(x):return type(x) in (int,float) and math.isfinite(x)
def vec(x,n):return isinstance(x,list) and len(x)==n and all(num(v) for v in x)
def integer(x):return type(x)==int or type(x)==float and x.is_integer()
def close(a,b,t=1e-5):
 if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(close(x,y,t) for x,y in zip(a,b))
 return num(a) and num(b) and abs(a-b)<=t
def cell(x):return vec(x,2) and all(integer(v) for v in x) and max(abs(x[0]),abs(x[1]))<128
def canvas_ok(c):
 return isinstance(c,dict) and c.get('connected') and not c.get('hidden') and c.get('visibility')=='visible' and c.get('display')!='none' and vec(c.get('rect'),4) and c['rect'][2]>0 and c['rect'][3]>0 and num(c.get('width')) and c['width']>0 and num(c.get('height')) and c['height']>0 and c.get('hit_center') is True
def host_ok(h):
 return isinstance(h,dict) and h.get('protocol')==WIRE and h.get('profile')==PROFILE and h.get('geometry')==GEOMETRY and h.get('model')==MODEL and h.get('nativeCanvasRequired') is True and h.get('enabled') is True
def view_ok(v):
 return isinstance(v,dict) and vec(v.get('logical_rect'),4) and v['logical_rect'][2]>0 and v['logical_rect'][3]>0 and vec(v.get('position'),3) and isinstance(v.get('basis'),list) and len(v['basis'])==3 and all(vec(b,3) for b in v['basis']) and v.get('keep_aspect') in [0,1] and num(v.get('orthographic_size')) and 12<=v['orthographic_size']<=145 and num(v.get('near')) and num(v.get('far')) and v['near']<v['far']
def packet_ok(p):
 if not isinstance(p,dict) or p.get('schema')!=WIRE or p.get('active') is not True or p.get('lineage')!=51 or p.get('seat')!=0 or not integer(p.get('session')) or p['session']<=0 or not integer(p.get('sequence')) or p['sequence']<=0 or not integer(p.get('tick')) or p['tick']<0 or not view_ok(p.get('view')):return False
 a=p.get('spacing_authority',{});t=p.get('terrain',{});h=p.get('hud',{})
 if a.get('profile')!=PROFILE or a.get('geometry')!=GEOMETRY or a.get('model')!=MODEL or a.get('native_model_identity')!=NATIVE_MODEL or a.get('count')!=4 or a.get('coordinate_space')!='square_xy' or a.get('native_direct_scene') is not True or a.get('native_canvas_required') is not True or a.get('host_native_draw_lease') is not False or a.get('save_mode')!=MODE:return False
 if t.get('width')!=257 or t.get('radius')!=128 or t.get('hex') is not False or not close(t.get('cell_m'),.85):return False
 try:
  cur,seen,known=[base64.b64decode(t[k],validate=True) for k in ('current_b64','explored_b64','known_terrain_b64')]
 except Exception:return False
 if len(cur)!=257*257 or len(seen)!=len(cur) or len(known)!=len(cur):return False
 def visible(c):return cell(c) and cur[(int(c[1])+128)*257+int(c[0])+128]>0
 for i,k in enumerate(known):
  x=i%257-128;y=i//257-128
  if max(abs(x),abs(y))>=128:
   if k!=255:return False
  elif not seen[i]:
   if k!=0 or cur[i]>0:return False
  elif k not in (1,2,3):return False
 for key in ('actors','sites','stocks','keeps','flags'):
  if not isinstance(p.get(key),list):return False
  for row in p[key]:
   if not isinstance(row,dict) or not visible(row.get('cell')) or not integer(row.get('id')) or row['id']<0 or 'goal' in row or 'path' in row:return False
   if key=='actors':
    if not integer(row.get('seat')) or not 0<=row['seat']<4:return False
    if not vec(row.get('world'),3) or not close(row.get('cell_world'),[row['cell'][0]*.85,0,row['cell'][1]*.85],1e-4):return False
   elif key=='sites' and (not isinstance(row.get('footprint'),list) or not row['footprint'] or not all(visible(c) for c in row['footprint'])):return False
 if not isinstance(h.get('selected'),list) or not all(any(a['id']==id and a.get('seat')==0 for a in p['actors']) for id in h['selected']):return False
 if not isinstance(h.get('lifecycle_commands'),list) or any(x.get('action') in ['request_save','confirm_save','cancel_save','resume_external_renderer'] for x in h['lifecycle_commands']):return False
 if not isinstance(h.get('world_input_exclusions'),list) or not all(vec(r,4) for r in h['world_input_exclusions']):return False
 return True
def current_gate(q):
 n=q.get('native') or {};p=q.get('packet') or {};c=q.get('canvas') or {}
 if not canvas_ok(c) or q.get('visible_canvases')!=1 or not host_ok(q.get('host')) or q.get('old_host') or q.get('status_visible') or q.get('service_worker') or not q.get('secure'):return False
 if n.get('schema')!=READBACK or n.get('title') is not False or n.get('transition') or not n.get('active') or not n.get('model_bound') or n.get('seats')!=4 or n.get('keep_nodes')!=4 or n.get('fog_size')!=257*257 or n.get('save_mode')!=MODE or not integer(n.get('tick')) or n['tick']<1:return False
 if not packet_ok(p) or abs(n['tick']-p['tick'])>8 or p.get('winner',-1)!=-1:return False
 if not p['actors'] or not p['keeps'] or not p['stocks']:return False
 # Underlying native canvas geometry must be current; reject stretch
 # distortion before logical->CSS pointer projection.
 v=p['view'];r=c['rect'];w,h=v['logical_rect'][2:]
 return abs((r[2]/r[3])/(w/h)-1)<=.02 and vec(n.get('viewport'),2) and close(n['viewport'],[w,h],.1)
def camera_key(p):
 v=p['view'];return [v[k] for k in ('logical_rect','position','basis','orthographic_size','keep_aspect','near','far')]
def overlap_sample(p):
 # Actual native logical cells, never visual node transforms. Visible rows
 # only; repeated cells across seats tracked separately, not same-seat proof.
 own={};any_cell={};same=[];cross=[]
 for row in p['actors']:
  key=(int(row['cell'][0]),int(row['cell'][1]));id=row['id'];seat=row.get('seat')
  if (seat,*key) in own:same.append({'seat':seat,'cell':list(key),'ids':[own[(seat,*key)],id]})
  else:own[(seat,*key)]=id
  for oldseat,oldid in any_cell.get(key,[]):
   if oldseat!=seat:cross.append({'cell':list(key),'seats':[oldseat,seat],'ids':[oldid,id]})
  any_cell.setdefault(key,[]).append((seat,id))
 return {'session':p['session'],'sequence':p['sequence'],'tick':p['tick'],'visible_actor_count':len(p['actors']),'owned_visible_count':sum(a.get('seat')==0 for a in p['actors']),'same_seat_overlaps':same,'cross_seat_overlaps':cross,'cells':[{'id':a['id'],'seat':a.get('seat'),'cell':a['cell'],'cell_world':a['cell_world']} for a in p['actors']]}
def project(v,world):
 # Independent direct orthographic native camera mathematics from
 # published actual basis. Actor hit height +0.52 is applied by caller.
 if not view_ok(v) or not vec(world,3):return None
 x,y,w,h=v['logical_rect'];H=v['orthographic_size'] if v['keep_aspect']==1 else v['orthographic_size']*h/w;W=H*w/h
 d=[a-b for a,b in zip(world,v['position'])]
 dot=lambda basis:sum(a*b for a,b in zip(d,basis))
 depth=-dot(v['basis'][2])
 if depth<v['near'] or depth>v['far']:return None
 return [x+w/2+dot(v['basis'][0])*w/W,y+h/2-dot(v['basis'][1])*h/H]
def css_point(v,c,p):
 x,y,w,h=v['logical_rect'];r=c['rect'];return [r[0]+(p[0]-x)*r[2]/w,r[1]+(p[1]-y)*r[3]/h]
def in_rect(p,r,pad=0):return r[0]-pad<=p[0]<=r[0]+r[2]+pad and r[1]-pad<=p[1]<=r[1]+r[3]+pad
def distance(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])
def hit_point(v,row):return project(v,[row['world'][0],row['world'][1]+.52,row['world'][2]])
def aim_candidate(previous,current):
 # Deliberately conservative optional action: only a stationary idle,
 # unloaded owned worker, stable across fresh distinct native packets.
 # All opening workers gather, so SKIP is normal. No moving worker guess.
 if not current_gate(previous) or not current_gate(current):return None
 a=previous['packet'];b=current['packet'];v=b['view'];c=current['canvas']
 if a['session']!=b['session'] or a['sequence']>=b['sequence'] or a['tick']>=b['tick'] or not close(camera_key(a),camera_key(b),.001) or not close(previous['canvas']['rect'],c['rect'],.1):return None
 if not b.get('input_allowed') or b['hud'].get('selected') or b['hud'].get('pending') or b['hud'].get('rally') or b['hud'].get('facility')!=-1 or b['hud'].get('lifecycle_state')!='battle':return None
 oldrows={r['id']:r for r in a['actors']}
 points={r['id']:hit_point(v,r) for r in b['actors']}
 for row in sorted(b['actors'],key=lambda r:r['id']):
  old=oldrows.get(row['id']);point=points[row['id']]
  if not old or row.get('seat')!=0 or row.get('kind')!='worker' or row.get('mode')!='idle' or old.get('mode')!='idle' or row.get('has_cargo') is not False or old.get('has_cargo') is not False:continue
  if row['cell']!=old['cell'] or not close(row['world'],old['world'],.04) or not close([row['world'][0],row['world'][2]],[row['cell_world'][0],row['cell_world'][2]],.15):continue
  if point is None or not in_rect(point,[v['logical_rect'][0]+18,v['logical_rect'][1]+18,v['logical_rect'][2]-36,v['logical_rect'][3]-36]):continue
  if any(in_rect(point,r,12) for r in b['hud']['world_input_exclusions']):continue
  # Minimum separation beyond old forgiving radius + visible movement
  # margin. Every currently visible other actor must be accounted.
  if any(r['id']!=row['id'] and (points[r['id']] is None or distance(point,points[r['id']])<40 or r['id'] not in oldrows or hit_point(v,oldrows[r['id']]) is None or distance(point,hit_point(v,oldrows[r['id']]))<40 or distance(point,points[r['id']])+2<distance(point,hit_point(v,oldrows[r['id']]))) for r in b['actors']):continue
  # Avoid known actual structures, stocks, flags in a conservative
  # projected radius. The exact actor direct hit would otherwise win;
  # off-screen/obscured geometry gets no optional tap.
  conflict=False
  for kind in ('sites','keeps','stocks','flags'):
   for obj in b[kind]:
    objpoint=project(v,obj.get('world'))
    if objpoint and distance(point,objpoint)<50:conflict=True
  if conflict:continue
  return {'id':row['id'],'cell':row['cell'],'cell_world':row['cell_world'],'world':row['world'],'logical':point,'point':css_point(v,c,point),'session':b['session'],'sequence':b['sequence'],'tick':b['tick'],'camera':camera_key(b),'canvas_rect':c['rect']}
 return None
def bracket(before,after):
 if not current_gate(before) or not current_gate(after):return False
 a,b=before['packet'],after['packet']
 return a['session']==b['session'] and 0<=b['tick']-a['tick']<=8 and b['sequence']>=a['sequence'] and close(camera_key(a),camera_key(b),.001) and close(before['canvas']['rect'],after['canvas']['rect'],.1) and not a.get('paused') and not b.get('paused')
