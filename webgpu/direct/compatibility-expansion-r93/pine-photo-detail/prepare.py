#!/usr/bin/env python3
"""Reproduce the exact R93 original photographic pine assets from CC0 donor bytes.
No interpolation, no image generation or synthetic sharpening, no protected assets.
Usage: python prepare.py /path/to/project/art/native-r82-environment
Requires Pillow + NumPy; refuses to overwrite any different bytes.
"""
from pathlib import Path
from PIL import Image
import argparse, hashlib, io, json, numpy as np, urllib.request
D=Path(__file__).resolve().parent
M=json.loads((D/'source-manifest.json').read_text())
P=json.loads((D/'overlay/art/native-r82-environment/R93-PINE-SOURCE-MANIFEST.json').read_text())
def digest(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def fetch(key):
 row=next(x for x in M['maps'] if x['name']==key)
 with urllib.request.urlopen(row['url'],timeout=55) as f:b=f.read(row['size']+1)
 need(len(b)==row['size'] and hashlib.md5(b).hexdigest()==row['md5'] and digest(b)==row['sha256'],'dealer source mismatch '+key)
 im=Image.open(io.BytesIO(b));need(list(im.size)==row['dimensions'],'original dimensions');return b,im

def output(dst,name,b):
 row=next(x for x in P['derived']['assets'] if Path(x['path']).name==name)
 need(digest(b)==row['sha256'] and len(b)==row['bytes'],'derived output mismatch '+name+'; pin compatible Pillow/NumPy versions or use trusted exact existing bytes')
 f=dst/name
 if f.exists():need(f.read_bytes()==b,'refusing different existing file '+name)
 else:f.write_bytes(b)

def png(im):
 f=io.BytesIO();im.save(f,format='PNG');return f.getvalue()
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('destination',type=Path);args=a.parse_args();args.destination.mkdir(parents=True,exist_ok=True)
 _,rgb=fetch('twig_diff_4k');_,alpha=fetch('twig_alpha_4k');b,bark=fetch('bark_diff')
 box=tuple(P['derived']['crop_native_pixels_from_4096']);rgba=rgb.convert('RGB').crop(box).convert('RGBA');rgba.putalpha(alpha.convert('L').crop(box))
 need(list(rgba.size)==P['derived']['new_atlas'],'exact unresized crop')
 output(args.destination,'pine_source4k_crop_rgba.png.bin',png(rgba))
 q=np.array(rgba);mask=q[:,:,3]>5;v=q[:,:,:3].astype(np.float32)/255;v[mask]=np.clip(v[mask]*[.84,.96,.75]+[.12,.19,.10],0,1);q[:,:,:3]=(v*255+.5).astype('uint8')
 output(args.destination,'pine_source4k_crop_tinted_rgba.png.bin',png(Image.fromarray(q)))
 output(args.destination,'pine_source2k_bark.jpg.bin',b)
 proof=(D/'overlay/art/native-r82-environment/R93-PINE-SOURCE-MANIFEST.json').read_bytes();dst=args.destination/'R93-PINE-SOURCE-MANIFEST.json';need(not dst.exists() or dst.read_bytes()==proof,'refusing different provenance');dst.write_bytes(proof)
 print('Exact original donor bytes and derived crop verified.')
