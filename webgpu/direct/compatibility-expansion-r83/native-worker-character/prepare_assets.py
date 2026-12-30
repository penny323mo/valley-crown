from pathlib import Path
import hashlib,json,struct,shutil,numpy as np
from PIL import Image
HERE=Path(__file__).resolve().parent
SRC=Path('/tmp/vc-r55-prep/character-art')
CURRENT=Path('/workspace/scratch/539b1a9434de/vc-r69-startup-private-stage/assets/roles/worker-team0.glb')
OUT=HERE/'art/native-r83-workers'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def req(v,msg):assert v,msg
def read(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];req(struct.unpack_from('<III',b,0)==(0x46546c67,2,len(b)),'GLB header');return b,json.loads(b[20:20+n]),b[28+n:]
def acc(j,b,i):
 a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];dt=np.dtype({5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]);cols={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
 return np.ndarray((a['count'],cols),dt,b,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',dt.itemsize*cols),dt.itemsize)).copy()
orig=SRC/'source-viking-farmer.glb';req(sha(orig)=='d3f06f10f877dd30cfe9b13f7204e4e9da1db4dd046f42e212f4fa14d2646a62','actual licensed source')
raw,j,b=read(orig);raw2,n,nb=read(CURRENT)
old=acc(n,nb,n['skins'][0]['inverseBindMatrices']);new=acc(j,b,j['skins'][0]['inverseBindMatrices'])
jn=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']];nn=[n['nodes'][i]['name'] for i in n['skins'][0]['joints']]
req(len(jn)==17 and len(nn)==20 and jn==nn[:17] and np.max(np.abs(new-old[:17]))<1e-6,'exact original/native rig bind identity')
prims=j['meshes'][0]['primitives']; kept=[];removed=[];roles={};positions=[]
for p in prims:
 role=j['materials'][p['material']]['name'];a={k:acc(j,b,v) for k,v in p['attributes'].items()};ix=acc(j,b,p['indices']);tris=len(ix)//3
 if role in ('Iron','Wood_Dark'):removed.append({'role':role,'triangles':tris});continue
 req(a['JOINTS_0'].max()<17 and np.max(np.abs(a['WEIGHTS_0'].sum(1)-1))<1e-5,'valid original body weights')
 kept.append(p);positions.append(a['POSITION'])
 roles[role]={'triangles':tris,'vertices':len(a['POSITION']),'attributes_sha256':{k:hashlib.sha256(v.tobytes()).hexdigest() for k,v in a.items()},'indices_sha256':hashlib.sha256(ix.tobytes()).hexdigest()}
req(sum(v['triangles'] for v in roles.values())==16816 and len(kept)==9,'authored mesh role count')
native=n['meshes'][0]['primitives'][0];native_pos=acc(n,nb,native['attributes']['POSITION']);pos=np.concatenate(positions)
req(np.max(np.abs(np.concatenate([pos.min(0),pos.max(0)])-np.concatenate([native_pos.min(0),native_pos.max(0)])))<.003,'native body bounds')
# Only remove the old donor axe surfaces and duplicate donor animations.
# Every kept accessor, material, skin binding, source node and BIN bytes untouched.
j['meshes'][0]['primitives']=kept;j.pop('animations',None)
j['asset']['generator']='Valley Crown R83 donor body extraction; original Vinish geometry/UV/skin preserved'
jb=json.dumps(j,separators=(',',':')).encode();jb+=b' ' *((-len(jb))%4)
payload=struct.pack('<III',0x46546c67,2,12+8+len(jb)+8+len(b))+struct.pack('<II',len(jb),0x4e4f534a)+jb+struct.pack('<II',len(b),0x004e4942)+b
target=OUT/'vinish-farmer-detail-body.glb';target.write_bytes(payload)
_,reparsed,bin2=read(target);req(bin2==b and reparsed['meshes'][0]['primitives']==kept and reparsed['skins']==j['skins'],'exact original geometry binary closure')
# Existing R55 true photo, byte-preserved tintable 2K diffuse. No resizing/upscale.
diff=SRC/'rough_linen_neutral_diff_r55_2k.png';normal=SRC/'rough_linen_nor_gl_2k.jpg';original=SRC/'rough_linen_diff_2k.jpg'
req(sha(diff)=='7f7ef6ab8144fee8d45e507308a2a135441158b7aeca7e0ccfb34d7bbc58c682' and sha(normal)=='c5733ad50cfe0f90c546f3d4076590c1c78a4fd1a83c967cc9c92dc8175b99e6' and sha(original)=='e71016e08dfebea1dd4e8a2a675e3b617a889a782af782f1abb795906f4db1b4','official source/derivative identity')
req(Image.open(diff).size==Image.open(normal).size==(2048,2052),'exact photographed dimensions')
shutil.copy2(diff,OUT/(diff.name+'.bin'))
im=Image.open(normal).convert('RGB').resize((1024,1026),Image.Resampling.LANCZOS)
v=np.asarray(im,dtype=np.float32)/127.5-1;nrm=np.linalg.norm(v,axis=2,keepdims=True);v=v/np.maximum(nrm,1e-6);v[nrm[:,:,0]<1e-6]=[0,0,1]
q=OUT/'rough_linen_nor_gl_r83_1k.jpg.bin';Image.fromarray(np.clip(np.rint((v+1)*127.5),0,255).astype(np.uint8),'RGB').save(q,format='JPEG',quality=96,subsampling=0,optimize=True)
req(Image.open(q).size==(1024,1026),'native derived normal resolution')
manifest={'schema':'vc-r83-original-worker-body-source/1','original_asset':{'url':'https://vinish-models.pages.dev/vikings/viking-farmer.glb','author':'Vinish.Dev','license':'CC-BY-4.0','sha256':sha(orig),'bytes':orig.stat().st_size},'source_mesh':{'retained_roles':roles,'triangles':16816,'removed_source_prop_roles':removed,'removed_source_animation_clips':['Idle','Walk','Run'],'original_binary_sha256':hashlib.sha256(b).hexdigest(),'original_body_range':[pos.min(0).tolist(),pos.max(0).tolist()]},'native_reference':{'sha256':sha(CURRENT),'body_triangles':5150,'tools_triangles':264,'body_range':[native_pos.min(0).tolist(),native_pos.max(0).tolist()],'native_bones':nn,'donor_bones':jn,'inverse_bind_max_abs_difference':float(np.max(np.abs(new-old[:17]))),'native_clips':[x['name'] for x in n['animations']]},'cloth':{'page':'https://polyhaven.com/a/rough_linen','license':'CC0-1.0','author':'Rico Cilliers / colormass','original_diffuse_sha256':sha(original),'original_normal_sha256':sha(normal),'source_size':[2048,2052],'diffuse':'existing R55 source-photo per-pixel neutral luminance (no spatial resize)','normal':'downsample to 1024x1026, vector renormalization'},'assets':{p.name:{'bytes':p.stat().st_size,'sha256':sha(p)}for p in OUT.iterdir() if p.is_file()},'actual_native_runtime':False,'public':False}
(HERE/'asset-receipt.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'triangle_count':16816,'max_bind_error':manifest['native_reference']['inverse_bind_max_abs_difference'],'assets':manifest['assets']},indent=2))
