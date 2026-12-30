#!/usr/bin/env python3
"""Exact official authored 2K atlas source mip extraction, no geometry or alpha invention."""
from pathlib import Path
import hashlib,struct,json,subprocess,io,numpy as np,zstandard
from PIL import Image
D=Path(__file__).resolve().parent;A=D/'art/native-r96-forest'
SRC=Path('/workspace/scratch/539b1a9434de/vc-r107-official-tree-sources')
OLD=Path('/workspace/scratch/539b1a9434de/vc-r100-four-visual-forward-fix-source/project/art/native-r96-forest')
DEC=Path('/workspace/scratch/539b1a9434de/vc-r82-exact-six-stage/stage/assets/tevy-decoders')
sha=lambda b:hashlib.sha256(b).hexdigest()
def glb(raw):
 n=struct.unpack_from('<I',raw,12)[0];return json.loads(raw[20:20+n]),raw[20+n+8:]
def img_bytes(g,b,i):
 v=g['bufferViews'][i['bufferView']];o=v.get('byteOffset',0);return b[o:o+v['byteLength']]
def dims(b):return struct.unpack_from('<II',b,20),struct.unpack_from('<I',b,40)[0]
def decode(data,alllevels):
 js='''const fs=require("node:fs");const dir=process.argv[1];const all=process.argv[2]==="all";const basisFactory=require(dir+"/basis_transcoder.js");(async()=>{const b=await basisFactory({wasmBinary:fs.readFileSync(dir+"/basis_transcoder.wasm")});b.initializeBasis();const k=new b.KTX2File(new Uint8Array(fs.readFileSync(0)));if(!k.isValid()||!k.startTranscoding())throw Error("invalid");for(let l=0;l<(all?k.getLevels():1);l++){const sz=k.getImageTranscodedSizeInBytes(l,0,0,13),rgba=new Uint8Array(sz);if(!k.transcodeImage(rgba,l,0,0,13,0,-1,-1))throw Error("transcode");process.stdout.write(Buffer.from(rgba));}k.close();k.delete();})().catch(e=>{console.error(e);process.exit(1)});'''
 return subprocess.run(['node','-e',js,str(DEC),'all' if alllevels else 'top'],input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True).stdout
def save(p,b):
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
def getmater(g,i):
 base=g['materials'][i]['pbrMetallicRoughness']['baseColorTexture'];t=g['textures'][base['index']]
 assert base.get('texCoord',0)==0 and not base.get('extensions')
 return g['images'][t.get('source',t.get('extensions',{}).get('KHR_texture_basisu',{}).get('source'))]
def uv_summary(g,mat_indices):
 out=[]
 for me in g['meshes']:
  for p in me['primitives']:
   if p['material'] not in mat_indices:continue
   assert 'TEXCOORD_0' in p['attributes']
   out.append({'mesh':me.get('name'),'uv_accessor':p['attributes']['TEXCOORD_0'],'material':g['materials'][p['material']]['name']})
 return out
out={};files={}
for role,slug,oldlod,oldpixels,sourcehash,mul,add in [
 ('beech','european-beech',2,512,'f0dc876f2eaebc9ee71777e3f459f9e0d4e5b70996e402db4b435d99d09fc526',[1.13,1.12,1.08],[18,15,17]),
 ('spruce','norway-spruce',1,1024,'63d364cdec9bbcef366c25ed0397d17f3cff57d3e62cf8aff2ce06fc987fbbf7',[1.13,1.13,1.10],[20,19,17])]:
 raw=(SRC/(slug+'-v1-lod0.glb')).read_bytes();assert sha(raw)==sourcehash;g,b=glb(raw)
 oldraw=(OLD/f'tevy-{slug}-lod{oldlod}-standard.glb').read_bytes();og,ob=glb(oldraw)
 matid=next(i for i,m in enumerate(g['materials']) if m.get('alphaMode')=='MASK');omatid=next(i for i,m in enumerate(og['materials']) if m.get('alphaMode')=='MASK')
 im=getmater(g,matid);oim=getmater(og,omatid)
 data=img_bytes(g,b,im);(w,h),levels=dims(data);assert (w,h,levels)==(2048,2048,12)
 original=decode(data,True);assert len(original)==sum(max(1,w>>m)*max(1,h>>m)*4 for m in range(levels))
 a=np.frombuffer(original,np.uint8).reshape(-1,4);graded=a.copy()
 # Match previous R101 exact aesthetic source RGB grade, every authored alpha mip byte untouched.
 graded[:,:3]=np.clip(np.rint(a[:,:3].astype(float)*np.asarray(mul)+np.asarray(add)),0,255).astype(np.uint8)
 assert np.array_equal(a[:,3],graded[:,3])
 outbytes=graded.tobytes();compressed=zstandard.ZstdCompressor(level=8).compress(outbytes)
 assert zstandard.ZstdDecompressor().decompress(compressed,max_output_size=len(outbytes))==outbytes
 old=img_bytes(og,ob,oim);oldrgba=np.array(Image.open(io.BytesIO(old)).convert('RGBA'))
 high=a[:w*h].reshape(h,w,4);resized=np.array(Image.fromarray(high).resize((oldpixels,oldpixels),Image.Resampling.BOX))
 hs=resized[:,:,3]>=107;os=oldrgba[:,:,3]>=107;inter=hs&os
 metrics={'alpha_iou_at_prior_size':float(inter.sum()/(hs|os).sum()),'alpha_pearson':float(np.corrcoef(resized[:,:,3].ravel(),oldrgba[:,:,3].ravel())[0,1]),'shared_visible_rgb_mae':float(np.abs(resized[:,:,:3].astype(float)-oldrgba[:,:,:3])[inter].mean())}
 assert metrics['alpha_pearson']>.90 and metrics['shared_visible_rgb_mae']<4
 mipcov=[];o=0
 for l in range(levels):
  n=max(1,w>>l)*max(1,h>>l);alpha=a[o:o+n,3];o+=n
  mipcov.append({'mip':l,'width':max(1,w>>l),'coverage_cut_0_42':float(np.mean(alpha>=108)),'coverage_cut_0_32':float(np.mean(alpha>=82)),'coverage_cut_0_36':float(np.mean(alpha>=92)),'coverage_cut_0_38':float(np.mean(alpha>=97))})
 name=f'{role}-leaf-rgba8-full-mips.bin'
 save(A/name,compressed);files[name]={'sha256':sha(compressed),'bytes':len(compressed),'raw_sha256':sha(outbytes),'raw_bytes':len(outbytes),'width':w,'height':h,'mip_count':levels-1,'codec':'zstd','original_alpha_all_mips_sha256':sha(a[:,3].tobytes()),'graded_alpha_all_mips_sha256':sha(graded[:,3].tobytes())}
 # Bark: compare same material semantic roles and original normalized atlas.
 bark_indices=[i for i,m in enumerate(og['materials']) if m.get('alphaMode')!='MASK']
 oldimages={getmater(og,i)['name'] for i in bark_indices};newmat=[i for i,m in enumerate(g['materials']) if m.get('alphaMode')!='MASK']
 newimages={getmater(g,i)['name'] for i in newmat};assert len(oldimages)==len(newimages)==1,(oldimages,newimages)
 oi=getmater(og,bark_indices[0]);ni=getmater(g,newmat[0]);obark=np.array(Image.open(io.BytesIO(img_bytes(og,ob,oi))).convert('RGBA'));nbdata=img_bytes(g,b,ni);(bw,bh),bl=dims(nbdata);btop=np.frombuffer(decode(nbdata,False),np.uint8).reshape(bh,bw,4);bres=np.array(Image.fromarray(btop).resize((obark.shape[1],obark.shape[0]),Image.Resampling.BOX))
 corr=[float(np.corrcoef(bres[:,:,c].ravel(),obark[:,:,c].ravel())[0,1]) for c in range(3)]
 mae=float(np.abs(bres[:,:,:3].astype(float)-obark[:,:,:3]).mean());bm={'old_pixels':[obark.shape[1],obark.shape[0]],'new_pixels':[bw,bh],'normalized_rgb_pearson':corr,'normalized_rgb_mae':mae,'old_material_names':[og['materials'][i]['name'] for i in bark_indices],'new_material_names':[g['materials'][i]['name'] for i in newmat],'old_image':oi['name'],'new_image':ni['name'],'actual_uv0_old':uv_summary(og,bark_indices),'actual_uv0_new':uv_summary(g,newmat),'compatible_layout_candidate':min(corr)>.8 and mae<12 and abs(bw/bh-obark.shape[1]/obark.shape[0])<.01}
 if bm['compatible_layout_candidate']:
  # Preserve all authored high bark source mips (no color grade, opaque). Zstd exact.
  br=decode(nbdata,True);assert len(br)==sum(max(1,bw>>m)*max(1,bh>>m)*4 for m in range(bl))
  bc=zstandard.ZstdCompressor(level=8).compress(br);assert zstandard.ZstdDecompressor().decompress(bc,max_output_size=len(br))==br
  bn=f'{role}-bark-high-source-mips.bin';save(A/bn,bc);files[bn]={'sha256':sha(bc),'bytes':len(bc),'raw_sha256':sha(br),'raw_bytes':len(br),'width':bw,'height':bh,'mip_count':bl-1,'codec':'zstd'}
 out[role]={'official_source_sha256':sourcehash,'leaf_source_name':im['name'],'leaf_source_sha256':sha(data),'leaf_uv0_old':uv_summary(og,[omatid]),'leaf_uv0_new':uv_summary(g,[matid]),'normalized_leaf_layout_metrics':metrics,'authored_coverage_by_cutoff':mipcov,'old_leaf_alpha_cut_0_42_coverage':float(np.mean(oldrgba[:,:,3]>=108)),'all_authored_alpha_bytes_unchanged':True,'color_grade_mul':mul,'color_grade_add':add,'bark':bm}
 print(role, 'leaf compressed',len(compressed),'coverage',mipcov[:3],'bark',bm,flush=True)
receipt={'schema':'vc-r107-exact-official-2k-tree-atlas-source-overlay/1','assets':out,'files':files,'actual_native_render':False,'no_upscaling':True,'authored_alpha_unchanged_all_levels':True,'official_source_and_payload_total_bytes':sum(p.stat().st_size for p in SRC.iterdir() if p.is_file())+sum(x['bytes'] for x in files.values())}
assert receipt['official_source_and_payload_total_bytes']<=25*1024*1024,receipt['official_source_and_payload_total_bytes']
save(A/'R107-OFFICIAL-2K-ATLAS-PROVENANCE.json',(json.dumps(receipt,indent=2,sort_keys=True)+'\n').encode())
print('total',receipt['official_source_and_payload_total_bytes'])
