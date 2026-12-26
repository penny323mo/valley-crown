"""Independent actual native export audit; no renderer and no fabricated data."""
import argparse,hashlib,json,math,struct,zlib
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('directory',type=Path)
p.add_argument('--credit-pins-json',type=Path,required=True)
p.add_argument('--paid-proof-json',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args();D=a.directory
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda p:json.loads(p.read_bytes())
m=J(D/'barracks-source.json');proof=J(a.paid_proof_json)
assert m['schema']=='vc-r196-native-barracks-local/1' and m['status']=='PRIVATE_ACTUAL_COMPLETED_BARRACKS_SOURCE' and m['key']=='site:barracks:0:complete'
assert not m['world_geometry'] and not m['public'] and not m['visual_admission'] and not m['actual_reusable_audit']
assert proof['kind']=='barracks' and proof['actual_paid_and_done'] and proof['id']==m['source_id'] and proof.get('completion_tick',proof.get('completion_observed_tick'))==m['source_tick'] and proof['cell']==m['source_cell']
assert [x-y for x,y in zip(proof['bank_before'],proof['cost'])]==proof['bank_after'] and proof['payment_tick']<=proof.get('completion_tick',proof.get('completion_observed_tick'))
assert m['source_license_pins']==J(a.credit_pins_json) and m['source_license_pins']
assert 0<m['triangles']<=12000 and 0<m['geometry_bytes']<=2*1024*1024 and 0<m['unique_texture_bytes']<=10*1024*1024
b=(D/m['geometry_file']).read_bytes();assert len(b)==m['geometry_bytes'] and H(b)==m['geometry_sha256']
def rgba_png(raw):
 assert raw[:8]==b'\x89PNG\r\n\x1a\n'
 off=8;chunks=[];head=None;ended=False
 while off<len(raw):
  assert off+12<=len(raw);size,typ=struct.unpack_from('>I4s',raw,off);off+=8;assert off+size+4<=len(raw)
  data=raw[off:off+size];off+=size;crc,=struct.unpack_from('>I',raw,off);off+=4;assert zlib.crc32(typ+data)&0xffffffff==crc
  if typ==b'IHDR':assert head is None and size==13;head=struct.unpack('>IIBBBBB',data)
  elif typ==b'IDAT':chunks.append(data)
  elif typ==b'IEND':assert size==0;ended=True;break
 assert ended and off==len(raw) and head and chunks
 w,h,depth,kind,compression,filt,interlace=head;assert 0<w<=2048 and 0<h<=2048 and depth==8 and kind in (2,6) and compression==filt==interlace==0
 bpp=4 if kind==6 else 3;stride=w*bpp;expected=h*(stride+1)
 dec=zlib.decompressobj();data=dec.decompress(b''.join(chunks),expected+1);assert len(data)==expected and dec.eof and not dec.unconsumed_tail and not dec.unused_data
 prev=bytearray(stride);out=bytearray()
 def paeth(a,b,c):
  p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c)
  return a if pa<=pb and pa<=pc else b if pb<=pc else c
 for y in range(h):
  f=data[y*(stride+1)];assert f in range(5);row=bytearray(data[y*(stride+1)+1:(y+1)*(stride+1)])
  for i in range(stride):
   left=row[i-bpp] if i>=bpp else 0;up=prev[i];upper_left=prev[i-bpp] if i>=bpp else 0
   pred=0 if f==0 else left if f==1 else up if f==2 else (left+up)//2 if f==3 else paeth(left,up,upper_left)
   row[i]=(row[i]+pred)&255
  if bpp==4:out.extend(row)
  else:
   for i in range(0,stride,3):out.extend(row[i:i+3]);out.append(255)
  prev=row
 return (w,h),bytes(out)
texture_sizes=0;unique=set();pixels=[]
for id,r in m['textures'].items():
 f=D/r['file'];assert f.parent==D and f.is_file();q=f.read_bytes();assert len(q)==r['bytes'] and H(q)==r['sha256']
 dims,raw=rgba_png(q);assert dims==(r['width'],r['height'])
 assert H(raw)==r['decoded_rgba_sha256'] and id==f"{r['width']}x{r['height']}-{H(raw)}"
 assert id not in unique and r['sources'];unique.add(id);texture_sizes+=len(q)
 pixels.append({'id':id,'sha256':r['sha256'],'bytes':len(q),'actual_decoded_rgba_sha256':H(raw),'sources':r['sources']})
assert texture_sizes==m['unique_texture_bytes']
shader_sha='bcfdaf9f64103d31e26549f6ce3f0f1df9865696ab05596641e2eeb99757404f'
for r in m['materials']:
 assert r['type'] in ('standard','role_shader') and set(r['maps'].values())<=unique
 if r['type']=='role_shader':assert r['shader_sha256']==shader_sha and H((D/r['shader_file']).read_bytes())==shader_sha and r['physical_model_scale']>0 and set(r['maps'])=={'stone_base','stone_normal','stone_arm','wood_base','wood_normal','roof_base','roof_normal'}
ranges=[];total=0;verts=0;degenerate=0;tested=0
cm=m['cell_m'];assert abs(cm-.85)<1e-6
mask={tuple(c) for c in m['actual_paid_cells']};assert len(mask)==len(m['actual_paid_cells'])
origin=[q*cm for q in m['source_cell']];yaw=m['source_yaw'];co,si=math.cos(yaw),math.sin(yaw)
def local(p,t):
 return tuple(sum(t[4*j+i]*p[j] for j in range(3))+t[12+i] for i in range(3))
def world(p):
 x,y,z=p;return (origin[0]+co*x+si*z,y,origin[1]-si*x+co*z)
def near(p):return tuple(math.floor(q/cm+.5) for q in (p[0],p[2]))
def overlap(tri,x,z,h):
 q=((x-h,z-h),(x+h,z-h),(x+h,z+h),(x-h,z+h));axes=[(1,0),(0,1)]
 for i in range(3):
  d=(tri[(i+1)%3][0]-tri[i][0],tri[(i+1)%3][1]-tri[i][1])
  if math.hypot(*d)>1e-12:axes.append((-d[1],d[0]))
 for u,v in axes:
  ap=[x*u+y*v for x,y in tri];bp=[x*u+y*v for x,y in q];eps=1e-8*math.hypot(u,v)
  if max(ap)<min(bp)+eps or max(bp)<min(ap)+eps:return False
 return True
def stream(s,slot,integer=False):
 r=s['streams'][slot];o=r['offset'];n=r['bytes'];count=r['count'];w=r['components'];assert o%4==0 and n==count*w*4 and o+n<=len(b) and n>0
 raw=b[o:o+n];assert H(raw)==r['sha256'];ranges.append((o,o+n))
 v=struct.unpack('<'+('i' if integer else 'f')*(count*w),raw)
 assert integer or all(map(math.isfinite,v))
 return [tuple(v[i:i+w]) for i in range(0,len(v),w)]
for s in m['surfaces']:
 assert s['source_index_convention']=='godot_clockwise' and 0<=s['material']<len(m['materials']) and s['node_path'] in m['actual_visible_nodes'] and len(s['local_matrix'])==16 and all(map(math.isfinite,s['local_matrix']))
 p=stream(s,'position');n=stream(s,'normal');ix=[x[0] for x in stream(s,'index',True)];assert len(p)==len(n)==s['vertices'] and len(ix)==s['triangles']*3 and all(0<=j<len(p) for j in ix)
 uv=stream(s,'uv') if 'uv' in s['streams'] else None
 color=stream(s,'color') if 'color' in s['streams'] else None
 tang=stream(s,'tangent') if 'tangent' in s['streams'] else None
 assert all(x is None or len(x)==len(p) for x in [uv,color,tang])
 r=m['materials'][s['material']]
 if r['type']=='role_shader':assert uv is not None and color is not None
 elif r['maps'] and not r['uv1_triplanar']:assert uv is not None
 if r.get('vertex_color_use_as_albedo'):assert color is not None
 wp=[world(local(q,s['local_matrix'])) for q in p]
 assert all(near(q) in mask for q in wp)
 for i in range(0,len(ix),3):
  j=ix[i:i+3];q=[wp[x] for x in j];tri=[(x,z) for x,_,z in q]
  if r['type']=='role_shader':assert max(uv[x][0] for x in j)-min(uv[x][0] for x in j)<1e-5
  u=[q[1][k]-q[0][k] for k in range(3)];v=[q[2][k]-q[0][k] for k in range(3)]
  cross=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
  degenerate+=math.hypot(*cross)<1e-10
  loX=math.ceil(min(x for x,z in tri)/cm-.5);hiX=math.floor(max(x for x,z in tri)/cm+.5)
  loZ=math.ceil(min(z for x,z in tri)/cm-.5);hiZ=math.floor(max(z for x,z in tri)/cm+.5)
  for z in range(loZ,hiZ+1):
   for x in range(loX,hiX+1):
    if overlap(tri,x*cm,z*cm,cm/2):assert (x,z) in mask;tested+=1
 total+=len(ix)//3;verts+=len(p)
ranges.sort();assert ranges and ranges[0][0]==0 and ranges[-1][1]==len(b) and all(x[1]==y[0] for x,y in zip(ranges,ranges[1:]))
assert total==m['triangles'] and set(range(len(m['materials'])))=={s['material'] for s in m['surfaces']}
size=len(b)+texture_sizes;assert size<=8*1024*1024,'mobile role source payload HOLD >8MiB (geometry/unique exact PNG)'
out={'schema':'vc-r196-independent-source-audit/1','actual_geometry_texture_audit':True,'manifest_sha256':H((D/'barracks-source.json').read_bytes()),'manifest_bytes':(D/'barracks-source.json').stat().st_size,'actual_geometry_sha256':H(b),'actual_geometry_bytes':len(b),'exact_native_paid_proof_sha256':H(a.paid_proof_json.read_bytes()),'exact_source_credit_pins_sha256':H(a.credit_pins_json.read_bytes()),'source_triangles':total,'source_vertices':verts,'source_surfaces':len(m['surfaces']),'source_unique_materials':len(m['materials']),'source_unique_texture_count':len(unique),'source_texture_bytes':texture_sizes,'combined_geometry_texture_bytes':size,'source_degenerate_triangles':degenerate,'actual_all_triangle_paid_cell_overlap_checks':tested,'actual_texture_pixel_audits':pixels,'actual_material_derivative_normal_equivalence':False,'public':False,'visual_admission':False}
assert not a.output.exists();a.output.write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='actual_texture_pixel_audits'},indent=2))
