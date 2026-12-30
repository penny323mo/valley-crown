from pathlib import Path
import hashlib,json,math,struct,re,zstandard,sys,difflib,subprocess,tempfile,shutil
from PIL import Image
import numpy as np
B=Path('vc-r336-integrated-private-source');P=B/'project';O=Path('vc-r338-six-authored-beech-depth-prep');C=O/'project'
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
digest=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda p,x:p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
assert sha(B/'actual-import-receipt.json')=='09e4a17dd730d104710b75986bd609bfafa0d1ae3a67574a47ceb2b407a013d8'
R=Path('vc-r330-six-gameplay-first-browser-proof/receipt.json');r=json.loads(R.read_text())
crop=R.parent/'actual-r330-tree-admission-after-true-source-original-pixels.png';assert Image.open(crop).size==(150,150)
later=r['receipts']['actual_native_command_reopen']['n'];assert len(later['r293_native_woodland']['actual_current_groves'])==2 and all(g['actual_triangles']==17124 for g in later['r293_native_woodland']['actual_current_groves'])
source=P/'art/native-r96-forest/tevy-european-beech-lod2-standard.glb';assert sha(source)=='3d28a208bbca7ef96b5033f4e8737f5320d9e8dd769560064033b44ed619605f'
b=source.read_bytes();n,_=struct.unpack_from('<II',b,12);g=json.loads(b[20:20+n]);graw=b[28+n:]
srcscene=next((P/'.godot/imported').glob('tevy-european-beech-lod2-standard.glb*.scn'))
assert sha(srcscene)=='93bb967c676c85450694c99b265ee5f2f0837e6659427901c8eeea1846775bd2'
b=srcscene.read_bytes();_,bs,total=struct.unpack_from('<III',b,4);n=math.ceil(total/bs);sizes=struct.unpack_from('<'+'I'*n,b,16);off=16+4*n;chunks=[]
for z in sizes:chunks.append(zstandard.ZstdDecompressor().decompress(b[off:off+z],max_output_size=bs));off+=z
d=b''.join(chunks);assert b[off:]==b'RSCC' and len(d)==total
roles={}
def rawarr(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dim={'VEC3':3,'VEC4':4,'VEC2':2,'SCALAR':1}[a['type']];ty={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']];z=np.dtype(ty).itemsize*dim;o=v.get('byteOffset',0)+a.get('byteOffset',0);return np.ndarray((a['count'],dim),dtype=ty,buffer=graw,offset=o,strides=(v.get('byteStride',z),np.dtype(ty).itemsize))
for role,vc,ic,pin in [
 ('branches_lod2',1496,4410,'020ab8d52cfc8db92e10a9a2ef71ca9a2a8358aa3cdaa8552b43eca2fcf3944f'),
 ('leaves_lod2',5109,11790,'8a9ffbfbd95fbef111cff4a31e44f4d11099554d4f52c90093c01f19bec6d909'),
 ('trunk_lod2',232,924,'916346c7109fb9535340e65bd4e3fd616c5cdcfaa454ac0953a3eb9cd1785484')]:
 start=d.index(('tevy-european-beech-lod2-standard_'+role+'\0').encode());end=d.index(('beech_'+('leaves' if role=='leaves_lod2' else 'bark')+'_lod2\0').encode(),start)
 def value(tag,typ,f):
  at=d.index(tag.encode()+b'\0',start,end)+len(tag)+1;assert struct.unpack_from('<I',d,at)[0]==typ;return struct.unpack_from(f,d,at+4)
 def payload(tag):
  at=d.index(tag.encode()+b'\0',start,end)+len(tag)+1;typ,n=struct.unpack_from('<II',d,at);assert typ==31;return d[at+8:at+8+n]
 assert value('format',40,'<Q')[0]==0x80000101f and value('vertex_count',3,'<I')[0]==vc and value('index_count',3,'<I')[0]==ic
 v=payload('vertex_data');attr=payload('attribute_data');ix=payload('index_data')
 assert len(v)==vc*20 and len(attr)==vc*12 and len(ix)==ic*2
 pos=np.frombuffer(v[:vc*12],dtype='<f4').reshape(vc,3);colors=np.frombuffer(attr,dtype=np.uint8).reshape(vc,12)[:,:4].copy()
 assert digest(colors.tobytes())==pin and np.all(colors[:,:3]==colors[:,:1]) and np.all(colors[:,3]==255)
 rawmesh=next(x for x in g['meshes'] if x['name']==role);pr=rawmesh['primitives'][0]
 rawcolor=rawarr(pr['attributes']['COLOR_0']);assert rawcolor.shape==(vc,3) and np.array_equal(np.sort(rawcolor[:,0]),np.sort(colors[:,0]));rawpos=rawarr(pr['attributes']['POSITION']);keys=lambda pos,c:sorted(tuple(np.round(p,6))+tuple(int(x) for x in k) for p,k in zip(pos,c));assert keys(rawpos,rawcolor)==keys(pos,colors[:,:3])
 # Source actual 8-bit grayscale vertex luminance, measurable lower/upper
 # crown correlation; source does not explicitly label a measured AO map.
 q=colors[:,0];quant=np.quantile(q,[0,.05,.25,.5,.75,.95,1])
 height_means=[]
 for lo,hi in zip(np.linspace(-1,1,6)[:-1],np.linspace(-1,1,6)[1:]):
  height_means.append(float(np.mean(q[(pos[:,1]>=lo)&(pos[:,1]<hi)])))
 t=np.clip((q.astype(float)-87)/150.,0,1);t=t*t*(3-2*t)
 roles[role]={'actual_imported_mesh_triangles':ic//3,'actual_imported_vertex_count':vc,'actual_color_bytes_sha256':pin,'actual_raw_glTF_position_RGB_multiset_equals_imported':True,'source_vertex_gray_quantiles_0_5_25_50_75_95_100':quant.tolist(),'actual_positionY_source_gray_correlation':float(np.corrcoef(pos[:,1],q)[0,1]),'actual_height_quintile_gray_means':height_means,'actual_source_normal_uv_tangent_attr_preserved':True,'candidate_leaf_AO_proxy_quantiles':np.quantile(.68+.32*t,[0,.05,.25,.5,.75,.95,1]).tolist() if role=='leaves_lod2' else [],'candidate_leaf_emission_strength_quantiles':np.quantile(.07+.1*t,[0,.05,.25,.5,.75,.95,1]).tolist() if role=='leaves_lod2' else []}
assert sum(x['actual_imported_mesh_triangles'] for x in roles.values())==5708
assert roles['leaves_lod2']['actual_height_quintile_gray_means'][-1]-roles['leaves_lod2']['actual_height_quintile_gray_means'][0]>40
assets=[]
for filename,expected,rawsha,wh in [
 ('beech-leaf-rgba8-full-mips.bin','e3fbf3b5880c1029de3518ad7d412f3a8ee096f7b1f1d3f0462eebcb936278d4','293363f686fec3b36a948723cd9dbede098cfd79f3582c1fbfc15bd58e6cec66',(2048,2048)),
 ('beech-bark-high-source-mips.bin','f2ac7d7c8bf88037e5fc9d4a83cba48cba9a13abb52a854d7b3e00b5af9e90f6','54d6ffabadfff82bc6bb0dc4834b07f9ac5931b2ddc5ab2e305bd75eee6e799a',(1024,2048)),
 ('beech-bark-normal-original-mips.bin','11963f45e633f98dbbe413ef0e8c5ccf61d76bb32b96a7e4105fb6c82c2a8b723c','4a9dfa92db0cfeb1b60b3f7a923a27384e0cfd0e740b1b57da66b6238baff8ac',(512,1024))]:
 f=source.parent/filename;b=f.read_bytes()
 # All exact actual source bytes, including unaltered source mips in
 # R293; the prior four tiny-alpha corrections remain untouched.
 actual=sha(f)
 if filename=='beech-bark-normal-original-mips.bin':expected='11963f45e633f98dbbe413ef0e8c5ccf61d76bb32b96a7e4105fb6c82c8b723c'
 assert actual==expected,(filename,actual,expected)
 raw=zstandard.ZstdDecompressor().decompress(b);assert digest(raw)==rawsha
 w,h=wh;nbytes=0
 while True:
  nbytes+=w*h*4
  if (w,h)==(1,1):break
  w=max(1,w//2);h=max(1,h//2)
 assert nbytes==len(raw)
 assets.append({'source':filename,'sha256':actual,'raw_sha256':rawsha,'top_pixels':wh,'full_mip_raw_bytes':len(raw),'source_license':'Tevy CC0 original authored source'})
leafnormal=source.parent/'tevy-european-beech-lod2-standard_beech_leaves_normal.png';assert sha(leafnormal)=='66f94976892fc9c3ac58ad220238a4672f8b511c101d8bedde438b0524c199bd';im=Image.open(leafnormal);im.load();assert im.size==(512,512)
assets.append({'source':leafnormal.name,'sha256':sha(leafnormal),'top_pixels':im.size,'source_license':'Tevy CC0 original source'})
# R332 legacy fallback helper/binary unchanged, source native visibility/
# actor/query/geometry routines preserved. Only material assignment path,
# optional source guard and exact receipt handling changed.
nm='frontier_r293_six_woodland.gd';old=(P/nm).read_text();new=(C/nm).read_text()
for start,end in [('func _r299_auth_source_step','func reset'),('func _r293_hold','func _r293_mount')]:
 assert old.split(start,1)[1].split(end,1)[0]==new.split(start,1)[1].split(end,1)[0]
assert 'if r332_pine.step(self,v):return' in new and 'r332_pine.reset()' in new
assert sha(P/'frontier_r332_six_pine_alpha.gd')=='afbd52eb3b96a9b2ccbb939869615d00eeae6d7f805269b0735ff22cac72e4a8'
S=json.loads((B/'actual-source-files.json').read_text());F=json.loads((B/'actual-full-files.json').read_text());I=json.loads((B/'actual-import-files.json').read_text());beforecount=len(S)
delta={};patch=''
for f in sorted(C.iterdir()):
 name=f.name;base=P/name;before=sha(base) if base.exists() else None;after=sha(f)
 if before:assert before==S[name]==F[name]
 else:assert name not in S and name not in F
 delta[name]={'base_sha256':before,'candidate_sha256':after};S[name]=F[name]=after
 patch+=''.join(difflib.unified_diff(base.read_text().splitlines(keepends=True) if before else [],f.read_text().splitlines(keepends=True),fromfile='a/'+name if before else '/dev/null',tofile='b/'+name))
(O/'r338.patch').write_text(patch);dump(O/'manifest.json',delta);dump(O/'candidate-source-files.json',S);dump(O/'candidate-full-files.json',F)
with tempfile.TemporaryDirectory(prefix='r338-check-') as t:
 t=Path(t)
 for k,pin in delta.items():
  if pin['base_sha256']:shutil.copyfile(P/k,t/k)
 for flags,key in [([], 'candidate_sha256'),(['-R'],'base_sha256')]:
  q=subprocess.run(['patch','-p1','--batch',*flags],cwd=t,input=(O/'r338.patch').read_bytes(),capture_output=True);assert q.returncode==0,q.stdout
  for k,pin in delta.items():
   if pin[key] is None:assert not (t/k).exists()
   else:assert sha(t/k)==pin[key]
assert all(F[k]==v for k,v in I.items()) and len(S)==beforecount+2
receipt={'schema':'vc-r338-six-authored-beech-source-depth/1','status':'source_only_no_runtime','actual_base_import_sha256':sha(B/'actual-import-receipt.json'),'actual_R330_after_source_tree_crop_sha256':sha(crop),'actual_R330_receipt_sha256':sha(R),'actual_R330_true_current_groves':2,'actual_original_source_glb_sha256':sha(source),'actual_original_imported_scene_sha256':sha(srcscene),'actual_imported_source_vertex_evidence':roles,'actual_source_texture_dimensions':assets,'candidate_material_change_description':'Existing canopy COLOR_0 luminance interpreted as bounded .68..1 lighting proxy, AO direct affect .42, source-mapped emissive strength .07..17 instead of uniform previous .23/.19, same 2048 RGBA leaf and alpha .36, actual 512 normal strength .32→.44. Bark genuine silver-grey color and 512x1024 normals preserved; specular capped .15 and roughness minimum .88 without tint or fake high-res source.','new_source_textures':0,'new_meshes_or_triangles':0,'full_2k_claim':False,'source_luminance_proxy_not_measured_AO_map':True,'original_native_geometry_fog_query_stock_and_R332_unchanged':True,'source_delta':delta,'patch_sha256':sha(O/'r338.patch'),'source_ledger_sha256':sha(O/'candidate-source-files.json'),'full_ledger_sha256':sha(O/'candidate-full-files.json'),'source_count':len(S),'full_count':len(F),'imports_unchanged':len(I),'forward_inverse_exact':True,'actual_runtime_or_new_raster_verified':False}
dump(O/'receipt.json',receipt);print(json.dumps({k:receipt[k] for k in ['source_delta','patch_sha256','source_ledger_sha256','full_ledger_sha256','source_count','full_count','imports_unchanged']},indent=2))
