#!/usr/bin/env python3
"""Color grade existing exact authored leaf mip RGB; every alpha byte unchanged."""
from pathlib import Path
import hashlib,json,numpy as np
B=Path('/workspace/scratch/539b1a9434de/vc-r100-four-visual-forward-fix-source/project/art/native-r96-forest')
D=Path(__file__).resolve().parent/'art/native-r96-forest'
spec={'spruce':(1024,'2d64a6eb61af28616e9b0b0f78f6789d411716f8cff343f0ae9e7fb0b5d37822',[1.13,1.13,1.10],[20,19,17]),'beech':(512,'7635f2cf5abe278708b4a87b01577588c1488806a7a452c48b265a52eaca7da5',[1.13,1.12,1.08],[18,15,17])}
sha=lambda b:hashlib.sha256(b).hexdigest()
out={}
for role,(dim,pin,mul,add) in spec.items():
 f=role+'-leaf-rgba8-full-mips.bin'
 raw=(B/f).read_bytes();assert sha(raw)==pin and len(raw)==sum((dim//2**m)**2*4 for m in range(dim.bit_length()))
 a=np.frombuffer(raw,np.uint8).reshape(-1,4);b=a.copy()
 # Bounded game art color-grade, no new spatial detail, pixel shifts, or alpha fill.
 b[:,:3]=np.clip(np.rint(a[:,:3].astype(float)*np.asarray(mul)+np.asarray(add)),0,255).astype(np.uint8)
 assert np.array_equal(a[:,3],b[:,3])
 top=a[:dim*dim];new=b[:dim*dim];visible=top[:,3]>=107
 blob=b.tobytes();assert len(blob)==len(raw)
 path=D/f
 if path.exists():assert path.read_bytes()==blob
 else:path.write_bytes(blob)
 out[role]={'file':f,'original_sha256':pin,'graded_sha256':sha(blob),'unchanged_bytes_length':len(blob),'pixels':dim,'mips':dim.bit_length()-1,'alpha_sha256':sha(a[:,3].tobytes()),'alpha_exact_all_levels':True,'rgb_mul':mul,'rgb_add_srgb_bytes':add,'source_visible_median_rgb':np.median(top[visible,:3],axis=0).tolist(),'graded_visible_median_rgb':np.median(new[visible,:3],axis=0).tolist(),'actual_raster':False}
p=D/'R101-WOODLAND-COLOR-GRADE.json';rec={'schema':'vc-r101-native-authored-leaf-color-grade/1','source':out,'original_source_topology_unchanged':True,'alpha_unchanged':True,'no_upscale':True,'source_only':True}
blob=(json.dumps(rec,indent=2,sort_keys=True)+'\n').encode()
if p.exists():assert p.read_bytes()==blob
else:p.write_bytes(blob)
print(json.dumps(rec,indent=2))
