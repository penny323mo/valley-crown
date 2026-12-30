from pathlib import Path
from PIL import Image,ImageFilter
import numpy as np
import hashlib
p=Path(__file__).resolve().parent
source=p/'cologne-lead-roof.jpg'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='fa65ea416fb43cfe86afe31d1f1df4c7f8e6a21344d2aef0ac3b0817f1976da0'
im=Image.open(source).convert('RGB');assert im.size==(3240,4320)
a=np.asarray(im.crop((560,900,2608,2948)),dtype=np.float32)/255.0
lum=.2126*a[:,:,0]+.7152*a[:,:,1]+.0722*a[:,:,2]
low=np.asarray(Image.fromarray(np.uint8(np.clip(lum*255,0,255))).filter(ImageFilter.GaussianBlur(230)),dtype=np.float32)/255.
gain=np.clip(np.median(low)/np.maximum(low,.12),.86,1.14)
lum=lum*gain;ratio=np.clip(lum/max(float(np.median(lum)),.01),.56,1.42)
old=np.asarray(Image.open(p/'art/native-r95-lead/tevy-castle-lead-lod0-diff-256.png.bin').convert('RGB'),dtype=np.float32)/255.
out=np.clip(ratio[:,:,None]*old.mean((0,1))[None,None,:],0,1)
def seamless_axis(x,axis,band=96):
 y=np.swapaxes(x,0,axis).copy()
 w=(.5*(1+np.cos(np.arange(band)*np.pi/(band-1))))[:,None,None]*.5
 l=y[:band].copy();r=y[-band:][::-1].copy()
 y[:band]=l*(1-w)+r*w;y[-band:]=(r*(1-w)+l*w)[::-1]
 return np.swapaxes(y,0,axis)
u=np.uint8(np.round(np.clip(seamless_axis(seamless_axis(out,0),1),0,1)*255))
assert u.shape==(2048,2048,3) and np.array_equal(u[0],u[-1]) and np.array_equal(u[:,0],u[:,-1])
target=p/'art/native-r95-lead/cologne-lead-photo-diff-2048.png.bin'
Image.fromarray(u).save(target,format='PNG',compress_level=9)
assert hashlib.sha256(target.read_bytes()).hexdigest()=='76381656476ede2a9b31e58c8c260871e8e8ca9eb776176788c78d1715d5193d'
