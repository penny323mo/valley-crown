from pathlib import Path
import hashlib,json,struct,io,collections,urllib.parse
from PIL import Image
BASE=Path('/workspace/scratch/539b1a9434de')
STAGE=BASE/'vc-r87-four-combined-product-private-stage'
RECEIPT=BASE/'vc-r87-four-combined-product-browser-proof/receipt.json'
OUT=Path(__file__).parent/'actual-resource-inventory.json'
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert sha(RECEIPT)=='ec57ec5cf3bd8fbb6f693121118b874de23c8b7e30d3fc8e14f27d074dd5863d'
assert sha(STAGE/'stage-receipt.json')=='c04f1171eb93bfe631c0ac468274375a6aef42056b8c087c114a18932a67a7cf'
r=json.loads(RECEIPT.read_text());assert r['failure']=="Error('Page.evaluate: Target crashed ')" and len(r['requests'])==len(r['responses'])==340
assert len(set(x['url'] for x in r['requests']))>0
counts=collections.Counter(x['url'] for x in r['requests']);responses=collections.Counter(x['url'] for x in r['responses']);assert counts==responses
rows=[];images=[];unsupported=[];assetgroups={}
def classify(path):
 if not path.startswith('assets/'):return path.split('/')[0] if '/' in path else 'root'
 s=path.split('/')
 return 'assets/'+s[1] if len(s)>2 else 'assets/root'
def picture(data,mime,owner,index):
 h=hashlib.sha256(data).hexdigest()
 try:
  if data.startswith(b'\xabKTX 20\xbb\r\n\x1a\n'):
   w,h0=struct.unpack_from('<II',data,20);fmt='KTX2'
  else:
   with Image.open(io.BytesIO(data)) as im:w,h0=im.size;fmt=im.format
  if not w or not h0:raise ValueError('zero dimensions')
 except Exception as e:
  unsupported.append({'owner':owner,'image':index,'mime':mime,'bytes':len(data),'error':str(e)});return
 # Estimated conservative RGBA8 uncompressed CPU texture allocation/mips;
 # not actual measured native/Three memory, compressed KTX may differ.
 images.append({'owner':owner,'image':index,'mime':mime,'format':fmt,'width':w,'height':h0,'sha256':h,'encoded_bytes':len(data),'rgba8_bytes':w*h0*4,'rgba8_mips_estimate':round(w*h0*4*4/3)})
def glb(data,owner):
 magic,version,size=struct.unpack_from('<4sII',data);assert magic==b'glTF' and version==2 and size==len(data)
 off=12;parts={}
 while off<len(data):
  n,kind=struct.unpack_from('<I4s',data,off);off+=8;parts[kind]=data[off:off+n];off+=n
 assert off==len(data)
 g=json.loads(parts[b'JSON']);binary=parts.get(b'BIN\0',b'')
 for i,row in enumerate(g.get('images',[])):
  if 'bufferView' not in row:unsupported.append({'owner':owner,'image':i,'uri':row.get('uri'),'error':'external image not duplicated in estimate'});continue
  view=g['bufferViews'][row['bufferView']];assert view['buffer']==0
  at=view.get('byteOffset',0);piece=binary[at:at+view['byteLength']];assert len(piece)==view['byteLength'];picture(piece,row.get('mimeType'),owner,i)
 return {'buffer_views_declared_bytes':sum(x['byteLength'] for x in g.get('bufferViews',[])),'image_count':len(g.get('images',[])),'binary_chunk_bytes':len(binary)}
for u,n in counts.items():
 path=urllib.parse.unquote(urllib.parse.urlparse(u).path).lstrip('/');p=STAGE/path;assert p.is_file()
 size=p.stat().st_size
 assert all(x['status']==200 and int(x['bytes'])==size for x in r['responses'] if x['url']==u),(path,size)
 row={'path':path,'requests':n,'bytes':size,'transferred_bytes':size*n,'sha256':sha(p),'group':classify(path)}
 rows.append(row)
 if p.suffix.lower() in ('.glb',):row['glb']=glb(p.read_bytes(),path)
 elif p.suffix.lower() in ('.png','.jpg','.jpeg','.webp','.ktx2'):picture(p.read_bytes(),p.suffix.lower(),path,None)
for a in rows:
 g=assetgroups.setdefault(a['group'],{'paths':0,'requests':0,'transferred_bytes':0,'glb_count':0,'glb_buffer_views_declared_bytes':0,'image_count':0,'rgba8_bytes':0,'rgba8_mips_estimate':0});g['paths']+=1;g['requests']+=a['requests'];g['transferred_bytes']+=a['transferred_bytes']
 if 'glb' in a:g['glb_count']+=1;g['glb_buffer_views_declared_bytes']+=a['glb']['buffer_views_declared_bytes']
for a in images:
 g=assetgroups[classify(a['owner'])];g['image_count']+=1;g['rgba8_bytes']+=a['rgba8_bytes'];g['rgba8_mips_estimate']+=a['rgba8_mips_estimate']
unique={x['sha256']:x for x in images}
o={'actual_browser_receipt_sha256':sha(RECEIPT),'actual_stage_sha256':sha(STAGE/'stage-receipt.json'),'actual_crash_text':r['failure'],'actual_requests':len(r['requests']),'unique_request_paths':len(counts),'actual_transferred_bytes_from_http_content_length':sum(x['transferred_bytes'] for x in rows),'actual_unique_file_bytes':sum(x['bytes'] for x in rows),'groups':assetgroups,'actual_img_inventory_rows':len(images),'actual_unique_img_bytes_hashes':len(unique),'estimated_decoded_rgba8_all_slots':sum(x['rgba8_bytes'] for x in images),'estimated_rgba8_mips_all_slots':sum(x['rgba8_mips_estimate'] for x in images),'estimated_decoded_rgba8_unique_hashes':sum(x['rgba8_bytes'] for x in unique.values()),'estimated_rgba8_mips_unique_hashes':sum(x['rgba8_mips_estimate'] for x in unique.values()),'scope':'HTTP receipt content-length and original staged byte audit; texture dimensions metadata only, estimated upper-model byte counts not actual residency; no browser memory, GPU allocation or crash causality measured','unsupported_image_rows':unsupported,'rows':rows,'images':images}
OUT.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in o.items() if k not in ('rows','images')},indent=2))
