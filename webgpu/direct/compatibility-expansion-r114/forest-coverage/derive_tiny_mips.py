from pathlib import Path
import hashlib,json,numpy as np,zstandard
R=Path('/workspace/scratch/539b1a9434de');D=Path(__file__).parent;P=R/'vc-r113-four-hd-staged-forest-private-source/project/art/native-r96-forest';A=P/'R107-OFFICIAL-2K-ATLAS-PROVENANCE.json'
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(A.read_bytes())=='12e1706861e12b6704cd93666804ebb90635fe90054a90569a72b7c3cf8b3e55'
source=json.loads(A.read_text());out={}
for role in ['beech','spruce']:
 name=role+'-leaf-rgba8-full-mips.bin';pin=source['files'][name];payload=(P/name).read_bytes();assert sha(payload)==pin['sha256'] and len(payload)==pin['bytes']
 raw=zstandard.ZstdDecompressor().decompress(payload,max_output_size=pin['raw_bytes']);assert len(raw)==pin['raw_bytes'] and sha(raw)==pin['raw_sha256'];arr=np.frombuffer(raw,np.uint8).reshape(-1,4);derived=arr.copy();top=(arr[:2048*2048,3].reshape(2048,2048)>=92);top_count=int(top.sum());changes=[];rows=[];o=0
 for level in range(12):
  w=max(1,2048>>level);n=w*w;al=arr[o:o+n,3].reshape(w,w);outalpha=derived[o:o+n,3].reshape(w,w);prior_count=int((al>=92).sum());target=(top_count*n)//(2048*2048)
  if w in [8,4] and prior_count<target:
   # Real authored top-level per-coarse-texel coverage, not new synthetic
   # opaque shape. Existing nonzero authored lower alpha is required.
   block=2048//w;support=top.reshape(w,block,w,block).sum(axis=(1,3));need=target-prior_count
   candidates=[]
   for y in range(w):
    for x in range(w):
     if 0<int(al[y,x])<92 and support[y,x]>0:candidates.append((int(al[y,x]),int(support[y,x]),y,x))
   candidates.sort(reverse=True)
   assert len(candidates)>=need and (need==len(candidates) or candidates[need-1][:2]!=candidates[need][:2]),'never break equal-source support ties arbitrarily'
   for old,count,y,x in candidates[:need]:
    assert old>0 and count>0 and old<92
    outalpha[y,x]=92
    changes.append({'raw_byte_offset':int((o+y*w+x)*4+3),'prior_alpha_byte':old,'new_alpha_byte':92,'mip_width':w,'mip':level,'xy':[x,y],'actual_top_authored_visible_texels_in_footprint':count,'top_footprint_texels':block*block})
  new_count=int((outalpha>=92).sum());assert new_count>=prior_count
  if new_count!=prior_count:assert new_count==target<=top_count*n/(2048*2048)
  rows.append({'width':w,'mip':level,'prior_coverage_fraction':prior_count/n,'derived_coverage_fraction':new_count/n,'source_top_coverage_floor_for_level':target,'alpha_changed_bytes':int((al!=outalpha).sum())})
  o+=n
 assert o==arr.shape[0] and np.array_equal(derived[:sum((2048>>l)**2 for l in range(8))],arr[:sum((2048>>l)**2 for l in range(8))])
 assert np.array_equal(derived[:,:3],arr[:,:3]) and int((derived[:,3]!=arr[:,3]).sum())==len(changes) and all(x['prior_alpha_byte']>0 and x['new_alpha_byte']==92 and x['mip_width'] in [8,4] for x in changes)
 assert np.all(derived[arr[:,3]==0,3]==0)
 out[role]={'source_file':name,'source_compressed_sha256':pin['sha256'],'source_raw_sha256':pin['raw_sha256'],'source_raw_bytes':pin['raw_bytes'],'source_top_alpha_sha256':sha(arr[:2048*2048,3].tobytes()),'derived_top_alpha_sha256':sha(derived[:2048*2048,3].tobytes()),'source_all_rgb_sha256':sha(arr[:,:3].tobytes()),'derived_all_rgb_sha256':sha(derived[:,:3].tobytes()),'derived_raw_sha256':sha(derived.tobytes()),'derived_raw_bytes':derived.nbytes,'alpha_byte_changes':changes,'coverage_rows':rows}
assert len(out['beech']['alpha_byte_changes'])==4 and len(out['spruce']['alpha_byte_changes'])==2
q={'schema':'vc-r114-tiny-mip-source-supported-coverage-derivative/1','actual_r107_source_provenance_sha256':sha(A.read_bytes()),'source_top_alpha_unchanged':True,'source_rgb_all_mips_unchanged':True,'authored_mips_width_ge_16_unchanged':True,'authored_mips_width_2_and_1_unchanged':True,'no_zero_alpha_promoted':True,'only_six_source_supported_nonzero_subthreshold_alpha_bytes_raised_to_existing_scissor_minimum':True,'source_coverage_target':'floor of genuine top-level alpha>=92 occupancy for each modified mip, never exceed top area fraction; preserve official levels already above target. Break equal authored lower alpha by genuine top footprint counts only. No change if equal evidence boundary.','actual_offline_derivative_hashes':out,'no_binary_output_written':True,'actual_engine_runtime_or_raster':False,'public':False}
f=D/'actual-derivative-audit.json';f.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(sha(f.read_bytes()));print(json.dumps({k:{'sha':v['derived_raw_sha256'],'changes':v['alpha_byte_changes']} for k,v in out.items()},indent=2))
