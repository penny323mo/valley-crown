#!/usr/bin/env python3
"""Official small GLB source audit; no archives, no output model/texture assets."""
from pathlib import Path
import hashlib,json,struct,urllib.request,subprocess,numpy as np
from PIL import Image
D=Path(__file__).resolve().parent
B=Path('/workspace/scratch/539b1a9434de/vc-r100-four-visual-forward-fix-source/project/art/native-r96-forest')
DEC=Path('/workspace/scratch/539b1a9434de/vc-r82-exact-six-stage/stage/assets/tevy-decoders')
sha=lambda b:hashlib.sha256(b).hexdigest()
def fetch(u,limit):
 with urllib.request.urlopen(urllib.request.Request(u,headers={'Accept-Encoding':'identity'}),timeout=30) as r:
  length=int(r.headers.get('Content-Length','0'));assert length<=limit and r.status==200
  raw=r.read(limit+1);assert len(raw)<=limit
 return raw
def glb(raw):
 assert raw[:4]==b'glTF' and struct.unpack_from('<I',raw,8)[0]==len(raw)
 n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);return g,raw[20+n+8:]
def image_bytes(g,blob,im):
 v=g['bufferViews'][im['bufferView']];a=v.get('byteOffset',0);return blob[a:a+v['byteLength']]
def dimensions(raw):
 assert raw[:12]==b'\xabKTX 20\xbb\r\n\x1a\n'
 return {'width':struct.unpack_from('<I',raw,20)[0],'height':struct.unpack_from('<I',raw,24)[0],'levels':struct.unpack_from('<I',raw,40)[0]}
def ktx_decode(data):
 script='''const fs=require("node:fs");const dir=process.argv[1]; const basisFactory=require(dir+"/basis_transcoder.js"); (async()=>{const b=await basisFactory({wasmBinary:fs.readFileSync(dir+"/basis_transcoder.wasm")});b.initializeBasis();const k=new b.KTX2File(new Uint8Array(fs.readFileSync(0)));if(!k.isValid()||!k.startTranscoding())throw Error("bad KTX");const w=k.getWidth(),h=k.getHeight(),sz=k.getImageTranscodedSizeInBytes(0,0,0,13),rgba=new Uint8Array(sz);if(sz!==w*h*4||!k.transcodeImage(rgba,0,0,0,13,0,-1,-1))throw Error("bad transcode");k.close();k.delete();process.stdout.write(Buffer.from(rgba));})().catch(e=>{console.error(e);process.exit(1)});'''
 r=subprocess.run(['node','-e',script,str(DEC)],input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
 dims=dimensions(data);return np.frombuffer(r.stdout,np.uint8).reshape(dims['height'],dims['width'],4)
def layout(high,old,dim):
 resized=np.array(Image.fromarray(high).resize((dim,dim),Image.Resampling.BOX)); ha=resized[:,:,3];oa=old[:,:,3]
 # Compare original normalized atlas cutout layout, independent of RGB grade.
 # Also report alpha coverage and masked color only where both cover.
 hs=ha>=107;os=oa>=107;intersection=hs&os;union=hs|os
 return {'normalized_alpha_mask_iou_at_existing_resolution':float(intersection.sum()/union.sum()),'alpha_pearson':float(np.corrcoef(ha.ravel(),oa.ravel())[0,1]),'high_resampled_coverage':float(hs.mean()),'old_coverage':float(os.mean()),'alpha_mean_absolute_difference_0_to_255':float(np.abs(ha.astype(float)-oa).mean()),'shared_visible_rgb_mae_0_to_255':float(np.abs(resized[:,:,:3].astype(float)-old[:,:,:3])[intersection].mean()) if intersection.any() else None,'not_uv_equivalence_proof':True}
out={}
for slug,role,dim,previous,expected_size,expected_sha in [
 ('european-beech','beech',512,2,3477372,'f0dc876f2eaebc9ee71777e3f459f9e0d4e5b70996e402db4b435d99d09fc526'),
 ('norway-spruce','spruce',1024,1,4735960,'63d364cdec9bbcef366c25ed0397d17f3cff57d3e62cf8aff2ce06fc987fbbf7')]:
 murl=f'https://tevy.dev/models/{slug}.json';mraw=fetch(murl,20000);m=json.loads(mraw);assert m['license']=='CC0-1.0';f=next(x for x in m['files'] if x['lod']==0);assert f['bytes']==expected_size and f['sha256']==expected_sha
 u='https://tevy.dev'+f['path'];raw=fetch(u,5000000);assert sha(raw)==expected_sha and len(raw)==expected_size;g,blob=glb(raw)
 ims=[]
 for im in g['images']:
  data=image_bytes(g,blob,im);ims.append({'name':im.get('name'),'mime':im['mimeType'],'sha256':sha(data),'bytes':len(data),**dimensions(data)})
 leafmat=[(i,x) for i,x in enumerate(g['materials']) if x.get('alphaMode')=='MASK']
 assert len(leafmat)==1,(slug,leafmat)
 i,mat=leafmat[0];tex=g['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]
 im=g['images'][tex['extensions']['KHR_texture_basisu']['source']];data=image_bytes(g,blob,im)
 high=ktx_decode(data);old=np.frombuffer((B/f'{role}-leaf-rgba8-full-mips.bin').read_bytes(),np.uint8,count=dim*dim*4).reshape(dim,dim,4)
 # R100 prior data has exact original alpha and original visible RGB.
 metrics=layout(high,old,dim)
 out[slug]={'metadata_url':murl,'metadata_sha256':sha(mraw),'license':m['license'],'source_url':u,'verified_exact_source_bytes':len(raw),'verified_sha256':sha(raw),'source_triangles':sum(g['accessors'][p['indices']]['count']//3 for mesh in g['meshes'] for p in mesh['primitives']),'source_materials':[v.get('name') for v in g['materials']],'image_sources':ims,'leaf_material':mat,'old_native_lod':previous,'prior_native_leaf_pixels':[dim,dim],'leaf_layout_metrics':metrics,'leaf_color_image':im.get('name'),'actual_render':False}
 print(slug,ims,metrics,flush=True)
(D/'official-lod0-atlas-audit.json').write_text(json.dumps({'schema':'vc-r107-read-only-official-authored-tree-atlas-audit/1','assets':out,'downloads_only_in_memory':True,'no_asset_files_written':True,'actual_game_runtime':False},indent=2,sort_keys=True)+'\n')
