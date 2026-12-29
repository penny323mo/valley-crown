"""R30 native recovery: exact source closure, typed compressed-normal delta proof,
cache-copy unchanged assets, actual Godot export, final read-only PCK audit.
No PCK editing and no deployment."""
from pathlib import Path
import sys,json,struct,hashlib,re
R=Path('/tmp/vc-r29-next')
sys.path.insert(0,str(R/'.github/vc-artifact/civic-crossroads-r274b-count-safe-private-official'))
from strict_crossroads_pack import parse,row,H,align16,contiguous_notice_block,canonical,expand,uid_map,uid_raw_records
D=Path('/tmp/vc-r30-pack')
S=Path('/tmp/vc-r29-native463-current/project')
OLD=Path('/tmp/vc-r28b-candidate/package/index.pck')
FIRST=Path('/tmp/vc-r29-native463-current/export/r29-current-recovery-prototype.pck')
FINAL=D/'index.pck'
UID='.godot/uid_cache.bin'
CHANGED={'frontier_v15_civic_crossroads_product_landscape_view.gdc','frontier_v21_crossroads_webgpu_bridge.gdc'}
BASE=Path('/tmp/vc-r29-work/native-current-nine/exact-base-manifest.json')
STAGING=Path('/tmp/vc-r29-work/native-current-nine/candidate-staging.json')
SPECIAL={
 '.godot/imported/covered-ram-game.glb-2b3f293cdd6bfd45b417ed6e698b9c04.scn':([116292,122692],55,'art/frontier_donor/covered-ram-game.glb'),
 '.godot/imported/fort.gltf-10b00b4f73055382be6b469ca63b1565.scn':([92527,351634],71,'art/fort/fort.gltf'),
 '.godot/imported/siege-workshop.glb-ceb2d1a267290e10bcc4c5b7457fbd09.scn':([99942],152,'art/settlement/siege-workshop.glb')}
def source_proof():
 b=BASE.read_bytes(); m=json.loads(b); p=json.loads(STAGING.read_bytes());assert H(b)==p['exact_base_source_manifest_sha256']=='2ef4e5a0ec97c5e1bc5930ce63edcdc27c0c1bec4e0fa55f7cf6269beebb5260'
 for k,v in p['changed_only'].items(): assert m[k]==v['base'];m[k]=v['candidate']
 actual={x.relative_to(S).as_posix():row(x.read_bytes()) for x in S.rglob('*') if x.is_file() and '.godot' not in x.relative_to(S).parts}
 assert all(not (S/k).is_symlink() for k in actual)
 assert len(m)==1768 and m==actual,{'changed':[k for k in m if k in actual and m[k]!=actual[k]],'missing':sorted(set(m)-set(actual)),'extra':sorted(set(actual)-set(m))}
 digest=H(json.dumps(actual,sort_keys=True,separators=(',',':')).encode())
 assert digest==p['candidate_source_manifest_sha256']=='1b024fdee80f0c8b02f6cbdae8140f218b031750c535118f44af178b315d824e'
 for k in m:
  if k.endswith(('.gd','.tscn','.tres')):assert not re.search(rb'\b(?:node_ids|id_paths|unique_id|get_node_by_unique_id|find_node_by_unique_id)\b',(S/k).read_bytes()),k
 return m,digest
def common():
 oldraw=OLD.read_bytes(); firstr=FIRST.read_bytes()
 assert row(oldraw)=={'bytes':57980276,'sha256':'0616db4e0882823b6ba0ee48b5330f28af03edc60d1f8c1f2cf00d5dfdc5c344'}
 assert row(firstr)=={'bytes':57983492,'sha256':'98dcb84228b434766d6bb4c1504925b2b9c2fd5e4a0af8d3841e099358258257'}
 ob,oi,ot,oe=parse(oldraw);fb,fi,ft,fe=parse(firstr)
 assert len(oe)==len(fe)==1761 and list(ot)==list(ft) and set(oe)==set(fe)
 assert oe[UID]==fe[UID]==(S/UID).read_bytes() and uid_map(oe[UID])==uid_map(fe[UID]) and len(uid_map(oe[UID]))==849
 assert all(oe[k]!=fe[k] and fe[k][:4]==b'GDSC' and len(fe[k])>16 for k in CHANGED)
 return oldraw,firstr,ob,oi,ot,oe,fb,fi,ft,fe
def apply():
 m,digest=source_proof()
 oldraw,firstr,ob,oi,ot,oe,fb,fi,ft,fe=common()
 scenes={k for k in oe if k.endswith('.scn') and oe[k]!=fe[k]}
 assert len(scenes)==44 and {k for k in oe if oe[k]!=fe[k] and k not in scenes}==CHANGED
 proof={}; ids=[]; decoded={};
 for k in sorted(scenes):
  x,fx=canonical(expand(oe[k])[0]);y,fy=canonical(expand(fe[k])[0])
  assert all(fx[f]==fy[f] for f in fx if f!='node_ids'),k
  ids+=fx['node_ids']
  special=None
  if k in SPECIAL:
   offsets,n,src=SPECIAL[k];assert len(x)==len(y) and [i for i,(a,b) in enumerate(zip(x,y)) if a!=b]==offsets and all(abs(x[i]-y[i])==1 for i in offsets)
   assert (D/f'{n}-old.scn').read_bytes()==oe[k] and (D/f'{n}-new.scn').read_bytes()==fe[k]
   assert row((S/src).read_bytes())==m[src]
   imp=(S/(src+'.import')).read_text();assert f'source_file="res://{src}"' in imp and f'"res://{k}"' in imp
   impmeta=(S/k.replace('.scn','.md5')).read_text()
   assert f'source_md5="{hashlib.md5((S/src).read_bytes()).hexdigest()}"' in impmeta and f'dest_md5="{hashlib.md5(fe[k]).hexdigest()}"' in impmeta
   special={'unchanged_exact_source':src,'source_row':m[src],'canonical_diff_offsets':offsets,'absolute_octet_deltas':[abs(x[i]-y[i]) for i in offsets]}
  else:assert x==y,k
  proof[k]={'old_raw':row(oe[k]),'new_raw':row(fe[k]),'old_canonical':row(x),'new_canonical':row(y),'old_fields':fx,'special':special}
  assert (S/k).is_file() and not (S/k).is_symlink() and (S/k).read_bytes()==fe[k]
 assert len(ids)==len(set(ids))==102
 log=(D/'mesh_diff.log').read_text();assert 'DIFF count 5 errors 0' in log and 'SCRIPT ERROR' not in log and 'ERROR:' not in log
 assert len(re.findall(r'key vertex_data',log))==4 and len(re.findall(r'decoded surface .* array [12] changed_count ',log))==8
 mx=[float(i) for i in re.findall(r'maxdelta ([\d.]+)',log)];assert len(mx)==8 and max(mx)<0.0001
 cache=S/'.godot/exported/133200997/file_cache';before=row(cache.read_bytes());known=set()
 for line in cache.read_text().splitlines():
  src,md5,stamp,dest=line.split('::');assert src.startswith('res://') and dest.startswith('res://');src=src[6:];dest=dest[6:]
  assert src in m and dest in scenes and dest not in known
  assert hashlib.md5((S/src).read_bytes()).hexdigest()==md5 and int((S/src).stat().st_mtime)==int(stamp)
  known.add(dest)
 assert known=={k for k in scenes if k.startswith('.godot/exported/')};assert len(known)==18
 # Preserve original typed scene bytes; no changes to any source or PCK.
 for k in scenes:(S/k).write_bytes(oe[k]);assert (S/k).read_bytes()==oe[k]
 assert row(cache.read_bytes())==before;source_proof()
 (D/'cache-application.json').write_text(json.dumps({'source_manifest_sha256':digest,'old_pack':row(oldraw),'first_pack':row(firstr),'scene_count':len(scenes),'canonical_equal':41,'typed_normal_tangent_quantization_only':3,'scene_proof':proof,'mesh_diff_log':row((D/'mesh_diff.log').read_bytes()),'mesh_diff_max':max(mx),'file_cache_unchanged':before,'publish':False},indent=2,sort_keys=True)+'\n')
 print('source proof PASS; 44 scene cache entries restored; 41 canonical exact, 3 five-byte bounded normal/tangent quantization; no PCK manipulation')
def final():
 m,digest=source_proof();oldraw,firstr,ob,oi,ot,oe,fb,fi,ft,fe=common()
 newraw=FINAL.read_bytes();nb,ni,nt,ne=parse(newraw)
 assert len(ne)==1761 and list(ot)==list(nt) and nb==ob
 assert newraw[:32]==oldraw[:32] and newraw[40:nb]==oldraw[40:ob]
 assert {k for k in oe if oe[k]!=ne[k]}==CHANGED
 assert all(fe[k]==ne[k] for k in CHANGED) and ne[UID]==oe[UID] and uid_raw_records(ne[UID])==uid_raw_records(oe[UID])
 assert sum(k.endswith('.scn') for k in ne)==46
 notices={k for k in oe if k.lower().endswith(('.md','.txt')) and any(i in k.lower() for i in ('license','credit','notice','copyright'))}
 assert len(notices)==22 and all(oe[k]==ne[k] and row(ne[k])==m[k] for k in notices)
 oldblock,oldorder=contiguous_notice_block(oldraw,ob,ot,oe,notices)
 newblock,neworder=contiguous_notice_block(newraw,nb,nt,ne,notices)
 assert oldblock[1]-oldblock[0]==newblock[1]-newblock[0] and set(neworder)==notices
 oldoutside=[k for k in sorted(ot,key=lambda k:ot[k]['offset']) if k not in notices];newoutside=[k for k in sorted(nt,key=lambda k:nt[k]['offset']) if k not in notices]
 assert oldoutside==newoutside
 pre=[k for k in oldoutside if ob+ot[k]['offset']<oldblock[0]]
 assert pre==[k for k in newoutside if nb+nt[k]['offset']<newblock[0]]
 delta=0
 for k in oldoutside:
  assert nt[k]['offset']==ot[k]['offset']+delta
  assert nt[k]['flags']==ot[k]['flags']==0 and nt[k]['offset_word_position']-ni==ot[k]['offset_word_position']-oi
  delta+=align16(nt[k]['size'])-align16(ot[k]['size'])
 assert ni==oi+delta and len(newraw)==len(oldraw)+delta
 cursor=nb
 for k in sorted(nt,key=lambda k:nt[k]['offset']):
  start=nb+nt[k]['offset'];assert start==align16(cursor) and newraw[cursor:start]==bytes(start-cursor);cursor=start+nt[k]['size']
 assert ni==align16(cursor) and newraw[cursor:ni]==bytes(ni-cursor)
 c=json.loads((D/'cache-application.json').read_text());assert c['first_pack']==row(firstr) and c['source_manifest_sha256']==digest
 assert all((S/k).read_bytes()==ne[k] and row(ne[k])==c['scene_proof'][k]['old_raw'] for k in c['scene_proof'])
 assert row((S/'.godot/exported/133200997/file_cache').read_bytes())==c['file_cache_unchanged']
 # Existing generated-scene node IDs preserved; search every other payload for potential new cross references to these old IDs. Existing incidental hits allowed only if exact payload.
 ids=[i for v in c['scene_proof'].values() for i in v['old_fields']['node_ids']]
 for i in ids:
  pat=struct.pack('<I',i)
  for k in CHANGED:
   assert pat not in ne[k],('new script reference',k,i)
 q={'status':'PASS_EXACT_CURRENT_PCK_TWO_GDC_ONLY_PRIVATE_RESEARCH','pack':row(newraw),'old_pack':row(oldraw),'entry_count':len(ne),'added_entries':[],'missing_entries':[],'changed_entries':{k:{'old':row(oe[k]),'new':row(ne[k])} for k in sorted(CHANGED)},'all_other_1759_payloads_exact':True,'all_46_scene_payloads_exact':True,'all_22_notice_payloads_exact':True,'uid_count':849,'uid_bytes_and_mapping_exact':True,'source_rows':1768,'source_manifest_sha256':digest,'cache_application':row((D/'cache-application.json').read_bytes()),'notice_block_old':oldblock,'notice_block_final':newblock,'notice_order_may_differ':oldorder!=neworder,'container_exact_delta_offsets':True,'compiler_sha256':H(Path('/tmp/vc-godot-463/godot').read_bytes()),'actual_browser_recovery_pending':True,'publish':False}
 (D/'pack-audit.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
 print(json.dumps(q,indent=2))
if __name__=='__main__':{'apply':apply,'final':final}[sys.argv[1]]()
