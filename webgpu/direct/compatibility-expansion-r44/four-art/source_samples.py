"""Detached samples from exact licensed current track photo; not gameplay UVs."""
import hashlib,json,sys
from pathlib import Path
from PIL import Image
p=Path(sys.argv[1])/'assets/terrain-pbr/track_photo.jpg'
sha=hashlib.sha256(p.read_bytes()).hexdigest()
assert sha=='cecd4c0003aecf8d44fd3b837890dc7c205c0b1978261107ad35098dbef5ea08'
im=Image.open(p).convert('RGB')
def lin(x):
 x/=255
 return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def avg(x,y,r):
 q=im.crop((x-r,y-r,x+r+1,y+r+1)).resize((1,1),Image.Resampling.BOX).getpixel((0,0))
 return [lin(i) for i in q]
w,h=im.size
samples=[]
for j in range(6):
 for k in range(6):
  x=(k+1)*w//7;y=(j+1)*h//7
  samples.append({'track':avg(x,y,2),'broad':avg(x,y,11),'shoulder':avg(x+8,y-8,2)})
print(json.dumps({'source_sha256':sha,'source_size':[w,h],'detached_samples':samples},sort_keys=True,separators=(',',':')))
