"""Actual exact Tevy licensed direct asset acquisition and original source
PBR textures. No model simulation, no image generation. Ephemeral CI only."""
from pathlib import Path
import base64,hashlib,json,os,struct,subprocess,sys
import zlib
D=Path(__file__).resolve().parent
assert len(sys.argv)==3 and os.environ.get('GITHUB_ACTIONS')=='true'
asset,three=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());H=lambda b:hashlib.sha256(b).hexdigest()
pins=J(D/'new-art-source-pins.json');A=J(D/'acquisition-receipt.json');de=J(D/'decoder-receipt.json');cpu=J(D/'actual-decoder-audit.json');ctx=J(D/'terrain-context-receipt.json')
assert pins['schema']=='vc-r187-actual-new-art-source-pins-v1' and pins['private'] and not pins['public'] and pins['actual_browser_visual_pending']
for f,k in [('acquisition-receipt.json','tevy_acquisition_sha256'),('decoder-receipt.json','tevy_decoder_sha256'),('actual-decoder-audit.json','tevy_cpu_decode_sha256'),('terrain-context-receipt.json','terrain_context_sha256')]:assert H((D/f).read_bytes())==pins[k]
assert A['license']=='CC0-1.0' and A['total_actual_bytes']==2482708 and not cpu['actual_visual_admission']
assert cpu['acquisition_receipt_sha']==pins['tevy_acquisition_sha256'] and cpu['decoder_receipt_sha']==pins['tevy_decoder_sha256']
existing=J(asset/'verified-assets.json');assert existing['schema']=='vc-r185-actual-assets-materialized-v1'
files=existing['files']
def actual_write(f,b,r):
 assert len(b)==r['bytes'] and H(b)==r['sha256'],f
 p=asset/f;p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists();p.write_bytes(b)
 files[f]={'bytes':len(b),'sha256':H(b)}
for r in A['rows']:
 assert r['source_url']=='https://tevy.dev'+r['path'] and r['path'].startswith('/models/') and r['file'].endswith('.glb')
 x=next(z for z in cpu['actual_rows'] if z['file']==r['file']);assert x['sha256']==r['sha256'] and x['actual_decoded_triangles']==r['triangles']
 b=subprocess.check_output(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-time','90','--max-filesize',str(r['bytes']),r['source_url']]);actual_write('tevy/'+r['file'],b,r)
for r in de['rows']:
 b=(three/r['source_package_path'].removeprefix('package/')).read_bytes();actual_write('tevy-decoders/'+r['file'],b,r)
raw={}
for f,r in pins['terrain_source_blobs'].items():
 sha=r['source_blob'];q=json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/git/blobs/'+sha]));assert q['sha']==sha and q['encoding']=='base64'
 b=base64.b64decode(q['content']);assert len(b)==r['bytes'] and H(b)==r['sha256'] and hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()==sha
 raw[f]=b
for n in ('meadow_photo.jpg','track_photo.jpg','MEADOW-PHOTO-PROVENANCE.json','LANDSCAPE-CREDITS.md','SOURCE-CREDITS.md'):actual_write('terrain-pbr/'+n,raw[n],ctx['rows'][n])
# Exact original previously decoded, licensed PNG source bytes are
# transported as base64 text only. No re-encoding and no dependency drift.
# Independently decode actual PNG pixels using standard library filters.
def rgb_pixels(b):
 assert b[:8]==b'\x89PNG\r\n\x1a\n'
 off=8;chunks=[];w=h=None
 while off<len(b):
  n=struct.unpack_from('>I',b,off)[0];typ=b[off+4:off+8];v=b[off+8:off+8+n];crc=struct.unpack_from('>I',b,off+8+n)[0];assert zlib.crc32(typ+v)&0xffffffff==crc;off+=12+n
  if typ==b'IHDR':
   w,h,depth,color,compression,filtermode,interlace=struct.unpack('>IIBBBBB',v);assert (w,h,depth,color,compression,filtermode,interlace)==(512,512,8,2,0,0,0)
  if typ==b'IDAT':chunks.append(v)
  if typ==b'IEND':break
 assert off==len(b) and w==h==512
 decoded=zlib.decompress(b''.join(chunks));stride=w*3;assert len(decoded)==h*(stride+1)
 pixels=bytearray(stride*h)
 def paeth(a,c,d):
  p=a+c-d;pa,pb,pc=abs(p-a),abs(p-c),abs(p-d);return a if pa<=pb and pa<=pc else c if pb<=pc else d
 for y in range(h):
  filt=decoded[y*(stride+1)];assert 0<=filt<=4
  for x in range(stride):
   i=y*stride+x;a=pixels[i-3] if x>=3 else 0;c=pixels[i-stride] if y else 0;d=pixels[i-stride-3] if x>=3 and y else 0;v=decoded[y*(stride+1)+1+x]
   pixels[i]=(v+(0 if filt==0 else a if filt==1 else c if filt==2 else (a+c)//2 if filt==3 else paeth(a,c,d)))&255
 return bytes(pixels)
for n,f in [('court_diff_512.res','court_diff.png'),('court_nor_gl_512.res','court_normal.png'),('court_arm_512.res','court_arm.png')]:
 assert H(raw[n])==ctx['rows'][n]['source_sha256']
 q=pins['exact_original_png_transport'][f];parts=[]
 for x in q['parts']:
  part=(D/x['path']).read_bytes();assert len(part)==x['bytes'] and H(part)==x['sha256'];parts.append(part)
 transport=b''.join(parts);assert len(transport)==q['transport_bytes'] and H(transport)==q['transport_sha256']
 b=base64.b64decode(transport);assert len(b)==q['original_png_bytes'] and H(b)==q['original_png_sha256'] and H(rgb_pixels(b))==q['original_pixels_sha256']==ctx['rows'][f]['original_pixels_sha256']
 actual_write('terrain-pbr/'+f,b,ctx['rows'][f])
existing['new_art_source_pins_sha256']=H((D/'new-art-source-pins.json').read_bytes());existing['tevy_licensed_cc0_actual_cpu_decode']=True;existing['new_art_visual_browser_pending']=True
(asset/'verified-assets.json').write_text(json.dumps(existing,indent=2,sort_keys=True)+'\n')
