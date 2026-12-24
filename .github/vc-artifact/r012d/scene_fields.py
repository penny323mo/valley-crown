"""Exact RSRC/RSCC and named node ID array proof imported from prior actual audited code."""
import hashlib,struct
import zstandard as zstd
H=lambda b:hashlib.sha256(b).hexdigest()
def expand(blob):
 if blob[:4]==b'RSRC':
  assert blob[-4:]==b'RSRC';return blob,{'storage':'RSRC','expanded_bytes':len(blob)}
 assert blob[:4]==blob[-4:]==b'RSCC'
 _,mode,bs,total=struct.unpack_from('<4sIII',blob)
 assert mode==2 and bs==4096 and 0<total<32*1024*1024
 n=total//bs+1;lengths=struct.unpack_from('<'+'I'*n,blob,16);o=16+4*n
 result=[]
 for i,z in enumerate(lengths):
  assert z>0 and o+z<=len(blob)-4
  block=blob[o:o+z]
  obj=zstd.ZstdDecompressor().decompressobj()
  expanded=obj.decompress(block)+obj.flush()
  assert obj.eof and obj.unused_data==b'' and len(expanded)==min(bs,total-i*bs)
  result.append(expanded);o+=z
 assert o==len(blob)-4
 expanded=b''.join(result);assert len(expanded)==total and expanded[-4:]==b'RSRC'
 return expanded,{'storage':'RSCC','mode':mode,'block_bytes':bs,'blocks':n,'expanded_bytes':total}
def key(k):
 z=k.encode()+b'\0';return struct.pack('<II',5,len(z))+z
def field(raw,k,typ):
 marker=key(k)+struct.pack('<I',typ)
 assert raw.count(marker)==1,(k,raw.count(marker))
 return raw.index(marker)+len(marker)
def canonical(raw):
 p=field(raw,'node_ids',32);n,=struct.unpack_from('<I',raw,p)
 assert 0<n<100
 start=p+4;end=start+4*n
 assert end<=len(raw)-4
 c=field(raw,'node_count',3)
 count,=struct.unpack_from('<I',raw,c);assert count==n and c<start
 ids=list(struct.unpack_from('<'+'I'*n,raw,start));assert len(set(ids))==n and all(0<i<2**31 for i in ids)
 pos=end
 for k,typ,want in [('conn_count',3,0),('conns',32,0),('node_paths',30,0),('id_paths',30,0),('editable_instances',30,0),('version',3,3)]:
  pre=key(k)+struct.pack('<II',typ,want)
  assert raw[pos:pos+len(pre)]==pre,(k,pos)
  pos+=len(pre)
 assert len(raw)-pos==12 and raw[-4:]==b'RSRC'
 canonical=raw[:start]+bytes(4*n)+raw[end:]
 return canonical,{'offset':start,'length':4*n,'node_count':count,'node_count_value_offset':c,'node_ids':ids,'empty_conn_count':True,'empty_node_paths':True,'empty_id_paths':True,'empty_editable_instances':True,'bundle_version':3,'footer_sha256':H(raw[end:])}
