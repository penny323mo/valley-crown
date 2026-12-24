"""Exact bounded Godot GDPC container proof, no PCK rewriting/output.

Only a single contiguous 16-byte-aligned physical block of the 20
previously observed pinned license/credit/notice entries may reorder.
All payload bytes, all other records, headers, padding and residual
bytes must reconstruct the exact qualified local raw PCK in memory.
"""
import hashlib, json, struct
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
row=lambda b:{'bytes':len(b),'sha256':H(b)}
KNOWN_NOTICE_PATHS=tuple(sorted([
'ui/REALM-COMMAND-PORTRAIT-CREDITS.md','ui/WOODLOT-PORTRAIT-CREDITS.md','ui/fonts/NOTO-LICENSE.txt',
'art/GODOT-LEGACY-NOTICES.txt','art/GODOT-LICENSE.txt','art/REALM-THIRD-PARTY-NOTICES.txt','art/GODOT-COPYRIGHT.txt',
'art/ASSET-CREDITS.md','art/LANDSCAPE-CREDITS.md','art/settlement/REALM-LOOKOUT-CREDITS.txt','art/settlement/SIEGE-WORKSHOP-CREDITS.txt',
'art/settlement/REALM-DRILLED-WHEAT-CREDITS.txt','art/strongholds/stone-keep-ensemble-credits.txt','art/strongholds/forecourt/SOURCE-CREDITS.md',
'art/frontier_donor/ASSET-CREDITS.txt','art/frontier_units/licenses/quaternius-ual2.txt','art/frontier_units/licenses/quaternius-outfits.txt',
'art/frontier_units/licenses/quaternius-base.txt','art/frontier_units/licenses/kaykit-animations.txt','art/frontier_units/licenses/quaternius-ual.txt'
]))
assert len(KNOWN_NOTICE_PATHS)==20
def parse(raw):
 assert raw[:4]==b'GDPC' and list(struct.unpack_from('<5I',raw,4))==[3,4,6,3,2]
 base,index=struct.unpack_from('<QQ',raw,24);assert base==112 and base<=index<len(raw)
 n,=struct.unpack_from('<I',raw,index);o=index+4;table={};payloads={};spans=[]
 for _ in range(n):
  k,=struct.unpack_from('<I',raw,o);o+=4;assert k>0 and k%4==0
  tag=raw[o:o+k];o+=k;name=tag.rstrip(b'\0').decode()
  p=Path(name);assert name and not p.is_absolute() and '..' not in p.parts and '\\' not in name and name not in table
  assert tag==name.encode()+bytes(k-len(name.encode()))
  offset_pos=o;off,z=struct.unpack_from('<QQ',raw,o);o+=16
  md=raw[o:o+16];o+=16;flags,=struct.unpack_from('<I',raw,o);o+=4
  start=base+off;end=start+z;assert flags==0 and base<=start<=end<=index
  data=raw[start:end];assert hashlib.md5(data).digest()==md
  table[name]={'offset':off,'size':z,'offset_word_position':offset_pos,'md5':md.hex(),'flags':flags}
  payloads[name]=data;spans.append((start,end,name))
 assert o==len(raw) and len(table)==n
 spans.sort();assert all(a[1]<=b[0] for a,b in zip(spans,spans[1:]))
 return base,index,table,payloads
def align16(n):return (n+15)//16*16
def contiguous_notice_block(raw,base,table,payloads,known):
 order=sorted(known,key=lambda k:table[k]['offset'])
 left=base+table[order[0]]['offset'];assert left%16==0
 cursor=left
 for k in order:
  t=table[k];start=base+t['offset'];end=start+t['size'];assert start==cursor and start%16==0
  cursor=align16(end);assert raw[end:cursor]==bytes(cursor-end)
  assert raw[start:end]==payloads[k]
 right=cursor
 for k,t in table.items():
  if k not in known:
   start=base+t['offset'];end=start+t['size'];assert end<=left or start>=right
 return (left,right),order
def make_reference_pin(raw,expected_entries,source_rows):
 base,index,table,payloads=parse(raw)
 actual={k:row(b) for k,b in payloads.items()};assert actual==expected_entries
 for k in KNOWN_NOTICE_PATHS:
  assert k in source_rows and source_rows[k]==actual[k] and k.endswith(('.md','.txt'))
  assert any(s in k.lower() for s in ('license','credit','notice','copyright'))
 block,order=contiguous_notice_block(raw,base,table,payloads,KNOWN_NOTICE_PATHS)
 return {'schema':'vc-exact-bounded-notice-container-v1','prior_raw_pack':row(raw),'entry_count':len(table),'header_sha256':H(raw[:base]),'directory_offset':index,'block':list(block),'directory_order':list(table),'notice_order':order,'notice_rows':{k:table[k]|actual[k] for k in KNOWN_NOTICE_PATHS},'other_offsets_sha256':H(json.dumps({k:t for k,t in table.items() if k not in KNOWN_NOTICE_PATHS},sort_keys=True,separators=(',',':')).encode()),'scope':'proof only: 20 named exact license notice payloads may move within one contiguous aligned block; original raw reconstructed SHA required, no altered shipped PCK'}
def verify(raw,expected_entries,source_rows,pin):
 assert pin['schema']=='vc-exact-bounded-notice-container-v1' and len(pin['notice_rows'])==20 and set(pin['notice_rows'])==set(KNOWN_NOTICE_PATHS)
 base,index,table,payloads=parse(raw);actual={k:row(b) for k,b in payloads.items()}
 assert actual==expected_entries and len(table)==pin['entry_count'] and len(raw)==pin['prior_raw_pack']['bytes']
 assert H(raw[:base])==pin['header_sha256'] and index==pin['directory_offset'] and list(table)==pin['directory_order']
 assert H(json.dumps({k:t for k,t in table.items() if k not in KNOWN_NOTICE_PATHS},sort_keys=True,separators=(',',':')).encode())==pin['other_offsets_sha256']
 block,order=contiguous_notice_block(raw,base,table,payloads,KNOWN_NOTICE_PATHS);assert list(block)==pin['block']
 left,right=block;proof=bytearray(raw);proof[left:right]=bytes(right-left);moved=[]
 for k in KNOWN_NOTICE_PATHS:
  t=table[k];p=pin['notice_rows'][k]
  assert actual[k]==source_rows[k]=={'bytes':p['bytes'],'sha256':p['sha256']}
  assert all(t[x]==p[x] for x in ('size','md5','flags','offset_word_position'))
  off=p['offset'];size=p['size'];prior=base+off;assert left<=prior<prior+size<=right
  proof[prior:prior+size]=payloads[k];struct.pack_into('<Q',proof,p['offset_word_position'],off)
  if off!=t['offset']:moved.append({'path':k,'prior_offset':off,'actual_offset':t['offset'],'size':size,'index_offset_word_position':t['offset_word_position'],'sha256':p['sha256']})
 assert row(proof)==pin['prior_raw_pack'],'unknown container difference outside exact notice block/offset words'
 return {'raw_pack':row(raw),'proof_only_canonical_prior_pack':row(proof),'all_entry_payloads_exact':True,'all_other_index_records_exact':True,'header_and_directory_order_exact':True,'exact_notice_block':list(block),'all_notice_padding_zero':True,'actual_notice_order':order,'moved_notice_entries':moved,'all_residual_bytes_prior_exact':True,'pack_modified_for_delivery':False}
