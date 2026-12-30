"""Offline exact Pillow-decoded RGB comparison, not native/Web qualification."""
from pathlib import Path
import io,sys,hashlib,json,time
from PIL import Image
D=Path(__file__).parent
p=json.loads((D/'actual-pack-audit.json').read_text())
ROOT=Path('/workspace/scratch/539b1a9434de/vc-r83-four-watchdog-product-source/project')
def h(b):return hashlib.sha256(b).hexdigest()
results=[]
for r in p['raw_art_files']:
 b=(ROOT/r['path']).read_bytes();assert h(b)==r['sha256'] and len(b)==r['bytes']
 im=Image.open(io.BytesIO(b));im.load();assert im.mode=='RGB'
 pixels=im.tobytes();metadata={k:im.info[k] for k in ('icc_profile','exif','xmp') if k in im.info}
 opts={}
 for codec in ('WEBP','PNG'):
  t=time.monotonic();f=io.BytesIO()
  if codec=='WEBP':im.save(f,format='WEBP',lossless=True,method=4,quality=100,exact=True,**metadata)
  else:im.save(f,format='PNG',optimize=True,compress_level=9,**{k:v for k,v in metadata.items() if k in ('icc_profile','exif')})
  out=f.getvalue();dec=Image.open(io.BytesIO(out));dec.load()
  equal=dec.mode==im.mode and dec.size==im.size and dec.tobytes()==pixels
  m_equal={k:dec.info.get(k)==v for k,v in metadata.items()}
  opts[codec]={'bytes':len(out),'sha256':h(out),'decoded_rgb_sha256':h(dec.tobytes()),'exact_decoded_rgb':equal,'preserved_profile_and_exif':m_equal,'encode_seconds':round(time.monotonic()-t,3)}
  assert equal
 best=min([('original',len(b)),*[(k,v['bytes']) for k,v in opts.items() if v['exact_decoded_rgb'] and all(v['preserved_profile_and_exif'].values())]],key=lambda x:x[1])
 q={'path':r['path'],'original_sha256':r['sha256'],'original_bytes':len(b),'original_encoding':im.format,'dimensions':list(im.size),'decoded_rgb_sha256':h(pixels),'original_metadata_keys':list(im.info),'original_icc_sha256':h(metadata['icc_profile']) if 'icc_profile' in metadata else None,'options':opts,'best_offline_codec':best[0],'best_offline_bytes':best[1],'offline_potential_saved_bytes':len(b)-best[1]}
 results.append(q);print(q['path'],q['original_bytes'],q['best_offline_codec'],q['best_offline_bytes'],q['offline_potential_saved_bytes'],flush=True)
report={'schema':'vc-r84-offline-exact-decoded-rgb-trial/1','source_pack_sha256':p['pack_sha256'],'source_files_count':len(results),'original_bytes':sum(r['original_bytes'] for r in results),'best_offline_bytes':sum(r['best_offline_bytes'] for r in results),'potential_saved_bytes':sum(r['offline_potential_saved_bytes'] for r in results),'decoder_scope':'Pillow decoded RGB (not Godot JPEG decoder or browser texture colorspace) exact; actual native and Web decoded pixel/mipmap/color-channel verification required before changing codecs','metadata_scope':'ICC/exif/xmp checked if present; original provenance and original source assets remain unchanged. Photoshop/dpi metadata not used for trial pixel decode, preserve original externally.','source_changed':False,'actual_game_runtime':False,'actual_export':False,'rows':results}
(D/'lossless-decoded-rgb-trial.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print('TOTAL',report['original_bytes'],report['best_offline_bytes'],report['potential_saved_bytes'])
