#!/usr/bin/env python3
"""Source-only R166: actual exported Timber ground textures -> private WebGPU PBR atlas.
Not a shader-equivalent replacement. Exact nearest current sight/road/paid/forecourt
masks retained; current-only conservative dark unknown/remembered ground. No game
state, new roads, fake screenshots or external assets. Requires actual R164 scene
manifest + actual original Godot shader+textures, not prospective source.
"""
from pathlib import Path
import argparse,hashlib,json,math,struct
import zstandard
import numpy as np
from PIL import Image
SHADER_SHA='3b35391a99f7dc22684781a4557d7e7a6890c1ad4d02b29abdbcdb4d03cc3978'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def mix(a,b,t):return a+(b-a)*t[...,None] if np.ndim(t)>0 else a+(b-a)*t
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
def nearest(im,u,v):
 h,w=im.shape[:2];return im[np.clip(np.floor(v*h).astype(np.int64),0,h-1),np.clip(np.floor(u*w).astype(np.int64),0,w-1)]
def linear(im,u,v,repeat=False):
 h,w=im.shape[:2];x=u*w-.5;y=v*h-.5;ix=np.floor(x).astype(np.int64);iy=np.floor(y).astype(np.int64);fx=x-ix;fy=y-iy
 tx=lambda a:a%w if repeat else np.clip(a,0,w-1);ty=lambda a:a%h if repeat else np.clip(a,0,h-1)
 return mix(mix(im[ty(iy),tx(ix)],im[ty(iy),tx(ix+1)],fx),mix(im[ty(iy+1),tx(ix)],im[ty(iy+1),tx(ix+1)],fx),fy)
def away(x):return np.sign(x)*np.floor(np.abs(x)+.5)
def local_grid(x,z,cell,hex_layout):
 q=x/cell;r=z/cell
 if not hex_layout:return away(q),away(r),q,r
 r=r/.8660254038;q=q-r*.5;s=-q-r;Q,R,S=away(q),away(r),away(s);dq,dr,ds=np.abs(Q-q),np.abs(R-r),np.abs(S-s)
 m=(dq>dr)&(dq>ds);n=~m&(dr>ds);Q=np.where(m,-R-S,Q);R=np.where(n,-Q-S,R);return Q,R,q,r
def srgb_norm(a):return np.clip(np.asarray(a,dtype=np.float32),0,1.)
def exact_paver_resource(path,expected):
 b=path.read_bytes();assert hashlib.sha256(b).hexdigest()==expected and b[:4]==b'RSCC'
 mode,bs,total=struct.unpack_from('<III',b,4);assert (mode,bs,total)==(2,4096,1398562)
 n=(total+bs-1)//bs;sizes=struct.unpack_from('<'+str(n)+'I',b,16);off=16+4*n;d=zstandard.ZstdDecompressor();raw=bytearray()
 for size in sizes:raw+=d.decompress(b[off:off+size]);off+=size
 assert len(raw)==total and b[off:]==b'RSCC' and raw[-4:]==b'RSRC';start=405;length=1398100
 assert struct.unpack_from('<I',raw,start-4)[0]==length
 return np.frombuffer(raw[start:start+512*512*4],dtype=np.uint8).reshape(512,512,4),hashlib.sha256(raw[start:start+length]).hexdigest()
def run(src:Path,out:Path,size:int,manifest:Path,paver_source:Path,pack_audit:Path):
 m=json.loads(manifest.read_text());assert m['schema']=='vc-actual-world-visible-frame-v1' and m['tick']==10 and m['requires_current_fog_port'];assert H(src/m['scene_file'])==m['scene_sha256'];assert not out.exists()
 # Exact known source shader, not a generic texture generator. Multiple possible terrain materials distinguished by actual role flags, reject ambiguity.
 mats=[x for x in m['materials'] if x.get('requires_shader') and x.get('shader_sha256')==SHADER_SHA and not x.get('shader_parameters_actual',{}).get('water',False) and not x.get('shader_parameters_actual',{}).get('decor',False)]
 assert len(mats)==1,[(x['id'],x.get('shader_sha256')) for x in mats];mat=mats[0];assert H(src/mat['shader_source'])==SHADER_SHA;u=mat['shader_parameters_actual'];assert u['fog_enabled'] is True and u.get('staff_overview',False) is False and u['realm_meadow_photo'] is True and u['civic_landscape'] is True
 assert manifest==(src/'scene.json') and 'metadata_derivation' not in m
 assert isinstance(u['atlas_radius'],(int,float)) and isinstance(u['cell_size'],(int,float));radius=int(u['atlas_radius']);cell=float(u['cell_size']);assert radius>0 and abs(cell-.85)<.001;hex_layout=u['hex_layout'];assert isinstance(hex_layout,bool)
 # Every texture required for an active branch verified from actual export. No invented or online texture substituted.
 loaded={};sources={}
 def tex(k):
  if k in loaded:return loaded[k]
  t=u[k];p=src/t['file'];assert p.is_file() and H(p)==t['sha256'];a=np.asarray(Image.open(p).convert('RGBA'),dtype=np.float32)/255.
  assert a.shape[:2]==(t['actual_image_height'],t['actual_image_width']);loaded[k]=a;sources[k]={'file':t['file'],'sha256':t['sha256'],'map_size':[a.shape[1],a.shape[0]],'source_resource_path':t.get('resource_path','')};return a
 # Actual current Timber terrain only binds diffuse pavers (town court flag false). For a genuinely improved physically based renderer, recover the EXACT corresponding licensed CC0 normal/ARM from the same exact R164 official PCK audit and authorized local source. Independently decode original diffuse first and demand top-level PNG pixels AND full mip chain hash equal actual exported diffuse. No synthetic normal map or unrelated texture.
 expected_pack_audit='799675cea0eea9106087cc325b69608110c8b468ae6eff66d8af476fd50c453e';assert H(pack_audit)==expected_pack_audit
 pack=json.loads(pack_audit.read_text())['entries'];credits=paver_source/'SOURCE-CREDITS.md';assert H(credits)=='56bb14717cbf34299fe66b53b758b05f2621da3d9241e52342287bb3cf8c1f24'
 mapped={}
 for filename in ('court_diff_512.res','court_nor_gl_512.res','court_arm_512.res'):
  key='art/strongholds/forecourt/'+filename;entry=pack[key];path=paver_source/filename;assert path.stat().st_size==entry['bytes'];mapped[filename]=exact_paver_resource(path,entry['sha256'])
 actual_diff=tex('town_pavers');diff,mip=mapped['court_diff_512.res'];assert np.array_equal(np.uint8(np.rint(actual_diff*255)),diff) and mip==u['town_pavers']['actual_pixel_data_sha256']
 for uniform,filename in [('town_pavers_normal','court_nor_gl_512.res'),('town_pavers_arm','court_arm_512.res')]:
  if not isinstance(u.get(uniform),dict) or 'file' not in u[uniform]:
   data,mip=mapped[filename];loaded[uniform]=data.astype(np.float32)/255.;sources[uniform]={'source_resource_path':'res://art/strongholds/forecourt/'+filename,'source_res_sha256':pack['art/strongholds/forecourt/'+filename]['sha256'],'actual_mip_sha256':mip,'source_license':'Poly Haven / Rob Tuytel Cobblestone Floor 001 CC0','source_credits_sha256':H(credits),'actual_r164_official_pack_audit_sha256':expected_pack_audit,'matching_actual_bound_diffuse_exact':True,'newly_applied_in_private_webgpu_port_not_old_godot_binding':True}
 # Orthographic world footprint from actual 45° camera and projection. PNG row 0 explicitly corresponds z min.
 cam=m['camera'];assert cam['projection']==1 and m['viewport']==[844,390];pos=np.array(cam['position']);ax=np.array(cam['x']);ay=np.array(cam['y']);az=np.array(cam['z']);assert abs(np.linalg.norm(ax)-1)<1e-4 and abs(abs(az[1])-math.sqrt(.5))<1e-4
 aspect=m['viewport'][0]/m['viewport'][1];height=float(cam['size']) if cam['keep_aspect']==1 else float(cam['size'])/aspect;width=height*aspect;corners=[]
 for sx in (-1,1):
  for sy in (-1,1):
   o=pos+ax*sx*width*.5+ay*sy*height*.5;d=-az;t=-o[1]/d[1];assert t>0;corners.append(o+t*d)
 corners=np.asarray(corners);lo=corners[:,[0,2]].min(axis=0)-.5;hi=corners[:,[0,2]].max(axis=0)+.5
 xx=np.linspace(lo[0],hi[0],size,endpoint=False)+((hi[0]-lo[0])/size*.5);zz=np.linspace(lo[1],hi[1],size,endpoint=False)+((hi[1]-lo[1])/size*.5);X,Z=np.meshgrid(xx,zz);Q,R,AQ,AR=local_grid(X,Z,cell,hex_layout);dim=2*radius+1
 within=(np.abs(Q)<=radius)&(np.abs(R)<=radius);cu=(Q+radius+.5)/dim;cv=(R+radius+.5)/dim;au=(AQ+radius+.5)/dim;av=(AR+radius+.5)/dim;wu=(X/cell+radius+.5)/dim;wv=(Z/cell+radius+.5)/dim
 source_sight=tex('sight_cells');assert source_sight.shape[:2]==(dim,dim)
 # Actual Godot DirtySight.now is a width×width row-major 0/255 array; texture pixels preserve current255 / explored128 / unknown0. Verify the entire exported texture current authority against the actual live model digest before any material work. This is a real orientation/authenticity gate, not guessed PNG UV convention.
 full_current=np.uint8(source_sight[...,0]>=.75)*255
 assert hashlib.sha256(full_current.tobytes(order='C')).hexdigest()==m['current_sight_sha'], 'actual exported sight texture/current map mismatch (or PNG row orientation)'
 sight=nearest(source_sight,cu,cv)[...,0];sight=np.where(within,sight,0.);current=sight>=.75
 legal=nearest(tex('civic_legal'),cu,cv)[...,0];reserved=(legal>=.75)&current;walkable=(legal>=.25)&current
 design=linear(tex('civic_atlas'),wu,wv);meadow=np.clip(design[...,2],0,1);fallow=np.clip(design[...,3]*(1-meadow*.7),0,1)
 # Actual source photo at original coherent physical wavelengths. Broad normalized palette detail, not painted new path or generated stock.
 photo=linear(tex('meadow_photo'),X*.32,Z*.32,True)[...,:3];RX=.9063*X-.4226*Z;RZ=.4226*X+.9063*Z;broad=linear(tex('meadow_photo'),RX*.123+.37,RZ*.123+.64,True)[...,:3]
 lum=lambda x:x[...,0]*.22+x[...,1]*.70+x[...,2]*.08
 band=np.clip((lum(photo)-.519)*2.4,-.16,.16);patch=np.clip((lum(broad)-.519)*3.1,-.20,.20)
 base=np.asarray([.318,.375,.232],np.float32);lush=np.asarray([.257,.348,.205],np.float32);dry=np.asarray([.376,.372,.25],np.float32);f=mix(base,lush,smooth(.02,.84,meadow));f=mix(f,dry,smooth(.04,.85,fallow)*.62)
 f*=1+(band*.55+patch*.75)[...,None];f+=np.asarray([-.012,.012,-.008],np.float32)*np.clip((photo[...,1]-photo[...,0])*7,-1,1)[...,None]
 # Material is genuinely richer physical PBR under WebGPU lights; preserve actual atlas nearest/legal authority. Source road diffuse, texture contrast modest, no fake road extent.
 grit=linear(tex('track_photo'),RX*.27+.29,RZ*.27+.71,True)[...,:3];dirt=mix(np.asarray([.36,.323,.265]),grit*np.asarray([.72,.76,.77]),.72);earth=mix(dirt,np.asarray([.46,.397,.30]),.43)
 tone=f.copy();rough=np.full(X.shape,.95,dtype=np.float32);metal=np.zeros(X.shape,dtype=np.float32);ao=np.ones(X.shape,dtype=np.float32);stone_mask=np.zeros(X.shape,dtype=np.float32);road_mask=np.zeros(X.shape,dtype=np.float32)
 if u.get('realm_mature_roads',False):
  route=linear(tex('mature_road_atlas'),wu,wv);bed=route[...,0]*reserved;ruts=route[...,1]*reserved;verge=route[...,2]*reserved;feeder=route[...,3]*walkable
  sheet=smooth(.018,.41,bed);edge=smooth(.025,.41,np.maximum(bed,verge*.62));wheel=smooth(.12,.77,linear(tex('projected_wheel_atlas'),wu,wv)[...,0]*reserved) if u.get('realm_worn_route_profile',False) else ruts
  tone=mix(tone,mix(f,earth,.68),edge*.72);tone=mix(tone,earth,sheet*.92);tone=mix(tone,earth*np.array([.81,.83,.78]),wheel*sheet*.67);tone=mix(tone,dirt,feeder*.45*(1-np.maximum(bed,ruts)));road_mask=np.maximum(sheet,edge);rough=mix(rough[...,None],np.full(rough.shape+(1,),.88),road_mask*.6)[...,0]
 else:
  main=design[...,0]*reserved;minor=design[...,1]*walkable*(1-main*.86);lane=smooth(.10,.63,main);tone=mix(tone,earth,lane*.88);tone=mix(tone,dirt,minor*.55*(1-lane));road_mask=lane
 assert not np.any((road_mask>.0001)&~reserved), 'road outside exact reserved authority'
 # Existing actual current paid/contact masks and gate apron. Non-current pixels never sample these into output.
 if u.get('district_contact_enabled',False):
  authority=(nearest(tex('paid_court_authority'),cu,cv)[...,0]>.5)&current;detail=linear(tex('paid_court_atlas'),au,av)*authority[...,None]
  soil=linear(tex('highland_soil'),X*.29,Z*.29,True)[...,:3];tone=mix(tone,mix(np.asarray([.35,.31,.235]),soil*np.asarray([.69,.72,.58]),.68),detail[...,2]*.84);tone=mix(tone,mix(np.asarray([.40,.34,.255]),grit*np.asarray([.76,.72,.64]),.64),detail[...,1]*.76)
  scan=linear(tex('town_pavers'),X/2.4,Z/2.4,True)[...,:3];tone=mix(tone,mix(np.asarray([.43,.40,.335]),scan*np.asarray([.78,.78,.72]),.68),detail[...,3]*.68);stone_mask=np.maximum(stone_mask,detail[...,3]*.68);ao*=1-.35*detail[...,0]
  gate_authority=(nearest(tex('timber_gate_authority'),cu,cv)[...,0]>.5)&current;apron=linear(tex('timber_gate_mask'),au,av)*gate_authority[...,None]
  tone=mix(tone,mix(np.asarray([.40,.34,.255]),grit*np.asarray([.83,.79,.70]),.76),apron[...,0]*.90);tone=mix(tone,mix(np.asarray([.44,.41,.35]),scan*np.asarray([.90,.88,.81]),.80),apron[...,1]*.92);stone_mask=np.maximum(stone_mask,apron[...,1]*.92)
  assert not np.any((detail.max(axis=2)>0)&~authority) and not np.any((apron.max(axis=2)>0)&~gate_authority)
 # Real source CC0 paver ARM+normal only where physically authorized stone. Grass/track are diffuse-only sources: no fabricated true scan normal claim.
 normal=np.zeros(X.shape+(3,),np.float32);normal[...,0:2]=.5;normal[...,2]=1.
 if np.any(stone_mask>.001):
  arm=linear(tex('town_pavers_arm'),X/2.4,Z/2.4,True)[...,:3];nrm=linear(tex('town_pavers_normal'),X/2.4,Z/2.4,True)[...,:3];rough=rough*(1-stone_mask)+arm[...,1]*stone_mask;metal=metal*(1-stone_mask)+arm[...,2]*stone_mask;ao=ao*(1-stone_mask*.55)+arm[...,0]*stone_mask*.55
  n0=mix(normal,nrm,stone_mask);v=n0*2-1;v/=np.maximum(np.linalg.norm(v,axis=2,keepdims=True),1e-6);normal=v*.5+.5
 # Strict conservative current authority: remembered/unknown never reveal terrain art, texture/page or road mask. No gameplay/visibility writes. Fog is intentionally a separate material gate, not assumed Web parity.
 unknown=np.asarray([.065,.088,.084],np.float32);tone=np.where(current[...,None],tone,unknown);rough=np.where(current,rough,1.);metal=np.where(current,metal,0.);ao=np.where(current,ao,1.);normal=np.where(current[...,None],normal,np.array([.5,.5,1.]));stone_mask=np.where(current,stone_mask,0.)
 assert np.all(tone[~current]==unknown) and not np.any(stone_mask[~current]) and int(current.sum())>0
 out.mkdir(parents=True);maps={'basecolor':np.uint8(np.rint(srgb_norm(tone)*255)),'normal':np.uint8(np.rint(srgb_norm(normal)*255)),'orm':np.uint8(np.rint(srgb_norm(np.stack([ao,rough,metal],axis=2))*255)),'current_authority':np.uint8(current*255)};files={}
 for k,data in maps.items():
  p=out/(k+'.png');Image.fromarray(data).save(p,optimize=True);files[k]={'file':p.name,'sha256':H(p),'bytes':p.stat().st_size}
 assert sum(x['bytes'] for x in files.values())<=6*1024*1024
 result={'schema':'vc-current-visible-terrain-pbr-atlas-v1','scope':'actual source photo textures and authorized geometry masks; private WebGPU PBR material port, not identical shader or gameplay fog qualification','source_scene_sha':m['scene_sha256'],'source_scene_manifest_sha':H(manifest),'original_scene_manifest_sha':H(src/'scene.json'),'source_shader_sha':SHADER_SHA,'source_material_id':mat['id'],'terrain_node_names':[n['name'] for n in m['nodes'] if mat['id'] in n['requires_shader_ids']],'viewport':m['viewport'],'actual_camera':cam,'world_uv_bounds_xz':[lo.tolist(),hi.tolist()],'png_row_zero_world_z':'min','resolution':[size,size],'files':files,'source_textures':sources,'current_pixels':int(current.sum()),'noncurrent_pixels':int((~current).sum()),'reserved_pixels':int(reserved.sum()),'actual_road_pixels':int((road_mask>.001).sum()),'authorized_stone_pixels':int((stone_mask>.001).sum()),'exact_source_current_authority_sha256':hashlib.sha256(full_current.tobytes(order='C')).hexdigest(),'exact_no_road_exterior':True,'exact_unknown_neutral':True,'actual_texture_orientation_requires_web_sample_validation':True,'road_fog_live_gameplay_not_qualified':True,'physically_based_surface_mode':'Three MeshStandardMaterial: real albedo, actual paver normal+ARM; diffuse-only field/track, authored roughness. No fake normal source.'}
 assert result['terrain_node_names'];(out/'terrain-pbr.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('actual_export_dir',type=Path);a.add_argument('out',type=Path);a.add_argument('--manifest',type=Path);a.add_argument('--paver-source',type=Path,required=True);a.add_argument('--pack-audit',type=Path,required=True);a.add_argument('--size',type=int,default=1024);x=a.parse_args();assert x.size in (512,1024);run(x.actual_export_dir,x.out,x.size,x.manifest or x.actual_export_dir/'scene.json',x.paver_source,x.pack_audit)
