from pathlib import Path
from io import BytesIO
from PIL import Image
import struct,json,sys
src,dst=map(Path,sys.argv[1:3]);raw=src.read_bytes();jlen=struct.unpack_from('<I',raw,12)[0]
g=json.loads(raw[20:20+jlen]);srcbin=raw[28+jlen:]; bin_out=bytearray()
img_by_view={info["bufferView"]:info for info in g["images"]}
def align4(buf,byte=0):
 buf.extend(bytes([byte])*((-len(buf))%4))
for i,b in enumerate(g['bufferViews']):
 offset=b.get('byteOffset',0); chunk=srcbin[offset:offset+b['byteLength']]
 if i in img_by_view:
  im=Image.open(BytesIO(chunk));im.thumbnail((512,512),Image.Resampling.LANCZOS);out=BytesIO()
  # Color, normal and packed data remain in the original channels. PNG avoids
  # adding lossy artifacts to compressed normal or roughness components.
  im.save(out,format='PNG',optimize=True);chunk=out.getvalue();img_by_view[i]['mimeType']='image/png'
 align4(bin_out);b['byteOffset']=len(bin_out);b['byteLength']=len(chunk);bin_out.extend(chunk)
align4(bin_out);g['buffers'][0]['byteLength']=len(bin_out)
data=bytearray(json.dumps(g,separators=(',',':')).encode());align4(data,32)
dst.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(data)+len(bin_out))+struct.pack('<I4s',len(data),b'JSON')+data+struct.pack('<I4s',len(bin_out),b'BIN\0')+bin_out)
