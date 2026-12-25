#!/usr/bin/env python3
"""R049 bounded military formation only; all 36 generated scenes from exact audited Outer guidance donor.
Never writes/modifies a PCK, no deployment, no synthetic proof."""
import hashlib,json,struct,sys,base64,zlib,subprocess,zipfile,stat,re,io
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'r025-guarded'))
from notice_container import parse,row,H,align16,KNOWN_NOTICE_PATHS,contiguous_notice_block
from scene_fields import expand,canonical
N=json.loads((D/'pins.json').read_bytes())
data=zlib.decompress(base64.b85decode(b''.join((D/f'source.part-{i:02d}').read_bytes() for i in range(N['source_parts']))))
assert H(data)==N['source_manifest_sha256'];S=json.loads(data);assert len(S)==N['source_count']==1179
UID='.godot/uid_cache.bin'
GDCS=set(N['changed_gdc']);ROOT=N['new_script'];NEW_GDC=ROOT+'.gdc';REMAP=ROOT+'.gd.remap'
ADDS={NEW_GDC,REMAP}
NOTICES=tuple(sorted(set(KNOWN_NOTICE_PATHS)|{N['existing_notice']}))
assert GDCS=={'frontier_v9_pocket_tactical_console_view.gdc','frontier_v9_console_district_d_lens_view.gdc'} and ROOT=='frontier_v9_bounded_group_formation' and len(NOTICES)==21
assert all(k in S for k in [g.removesuffix('.gdc')+'.gd' for g in GDCS]+[ROOT+'.gd',ROOT+'.gd.uid'])
def uid_map(b):
 n,=struct.unpack_from('<I',b);o=4;d={}
 for _ in range(n):
  u,l=struct.unpack_from('<QI',b,o);o+=12;assert 0<u<2**63 and 0<l<=len(b)-o
  k=b[o:o+l].decode();o+=l;assert k.startswith('res://') and k not in d;d[k]=u
 assert o==len(b) and n==len(set(d.values()));return d
def sidecar(b):
 assert b.startswith(b'uid://') and b.endswith(b'\n') and b.count(b'\n')==1
 a='abcdefghijklmnopqrstuvwxy012345678';u=0
 for c in b[6:-1].decode():u=u*34+a.index(c)
 assert 0<u<2**63;return u
def safe(k):
 p=Path(k);assert not p.is_absolute() and '..' not in p.parts and '\\' not in k;return p
def git(p,*a):return subprocess.check_output(['git','-C',str(p),*a])
def verify_source(p):
 actual={x.relative_to(p).as_posix():row(x.read_bytes()) for x in p.rglob('*') if x.is_file() and '.godot' not in x.relative_to(p).parts}
 assert actual==S,{'changed':[k for k in S if k in actual and S[k]!=actual[k]],'missing':sorted(set(S)-set(actual)),'extra':sorted(set(actual)-set(S))}
 pat=re.compile(rb'\b(?:node_ids|id_paths|unique_id|get_node_by_unique_id|find_node_by_unique_id)\b')
 for k in S:
  x=p/safe(k);assert not x.is_symlink()
  if k.endswith(('.gd','.tscn','.tres')):assert not pat.search(x.read_bytes()),k
 assert (p/'frontier_v9_console_district_d_lens_view.gd').read_text().count('preload("res://'+ROOT+'.gd")')==1 and (p/(ROOT+'.gd.uid')).read_text()==N['new_uid']+'\n'
def stage(repo,p):
 assert not p.exists() and git(repo,'rev-parse','HEAD').decode().strip()==N['source_commit'] and git(repo,'rev-parse','HEAD^{tree}').decode().strip()==N['source_tree']
 objects={}
 for l in git(repo,'ls-tree','-r','-z','HEAD').split(b'\0'):
  if l:
   t,k=l.split(b'\t',1);objects[k.decode()]=t.decode().split()
 p.mkdir()
 for k,v in sorted(S.items()):
  mode,typ,sha=objects['rebuild/'+k];assert mode=='100644' and typ=='blob'
  b=git(repo,'cat-file','blob',sha);assert row(b)==v,k
  x=p/safe(k);x.parent.mkdir(parents=True,exist_ok=True);x.write_bytes(b)
 verify_source(p)
def load_donor(f):
 assert row(f.read_bytes())==N['donor_outer']
 with zipfile.ZipFile(f) as z:
  assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','reference/reference-audit.json','reference/reference.zip']
  audit=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip');cache=z.read('cache-application.json')
 assert row(inner)==N['donor_inner'] and H(audit)==N['donor_audit_sha256'] and H(cache)==N['donor_cache_sha256']
 p=json.loads(audit);c=json.loads(cache)
 assert p['source_commit']==N['donor_source_commit'] and p['source_tree']==N['donor_source_tree'] and p['pack']==N['donor_pack'] and p['entry_count']==1171 and p['uid_count']==559 and not p['release_ready'] and not p['publish']
 assert p['changed_existing_scene_key'] is None and p['exact_other_entries']==1167
 assert len(c['generated_rows'])==36 and c['generated_rows']=={k:p['entries'][k] for k in p['scene_proof']}
 assert c['uid']==p['entries'][UID] and c['new_entries']=={k:p['entries'][k] for k in p['added_entries']}
 with zipfile.ZipFile(io.BytesIO(inner)) as z:
  assert z.testzip() is None and len(z.namelist())==57 and len(set(z.namelist()))==57
  files={k:z.read(k) for k in z.namelist()};assert {k:row(b) for k,b in files.items()}==p['files']
 raw=files['index.pck'];assert row(raw)==p['pack']
 base,index,t,e=parse(raw);assert len(e)==1171 and {k:row(v) for k,v in e.items()}==p['entries']
 assert len(p['scene_proof'])==36 and sum(k.endswith('.scn') for k in e)==38
 assert len(uid_map(e[UID]))==559 and all(e[g][:4]==b'GDSC' for g in GDCS)
 return p,files,raw,base,index,t,e
def layout(raw,oldraw,t,e,oldbase,oldtable,olde):
 base,index,table,payload=parse(raw);assert base==oldbase and table==t and payload==e
 assert raw[:32]==oldraw[:32] and raw[40:base]==oldraw[40:oldbase]
 assert [k for k in table if k not in ADDS]==list(oldtable)
 assert [k for k in sorted(table,key=lambda k:table[k]['offset']) if k not in NOTICES and k not in ADDS]==[k for k in sorted(oldtable,key=lambda k:oldtable[k]['offset']) if k not in NOTICES]
 cursor=base
 for k in sorted(table,key=lambda k:table[k]['offset']):
  r=table[k];start=base+r['offset'];assert start==align16(cursor) and raw[cursor:start]==bytes(start-cursor);cursor=start+r['size']
 assert index==align16(cursor) and raw[cursor:index]==bytes(index-cursor)
 block,order=contiguous_notice_block(raw,base,table,payload,NOTICES)
 oldblock,oldorder=contiguous_notice_block(oldraw,oldbase,oldtable,olde,NOTICES)
 assert block[1]-block[0]==oldblock[1]-oldblock[0] and all(payload[k]==olde[k] and row(payload[k])==S[k] for k in NOTICES)
 return block,order
def inspect(project,raw,p,oldraw,base,t0,e0,final,require_cache=True):
 _,_,t,e=parse(raw);assert set(e)==set(e0)|ADDS and len(e)==N['entry_count']==1173,{'missing':sorted((set(e0)|ADDS)-set(e)),'extra':sorted(set(e)-(set(e0)|ADDS))}
 scenes=set(p['scene_proof']);assert len(scenes)==36
 changed={k for k in e0 if e[k]!=e0[k] and k not in scenes};assert changed==GDCS|{UID},sorted(changed)
 expected=uid_map(e0[UID]);key='res://'+ROOT+'.gd'
 assert len(expected)==559 and key not in expected
 expected[key]=sidecar((project/(ROOT+'.gd.uid')).read_bytes())
 assert len(expected)==N['uid_count']==560 and uid_map(e[UID])==expected
 if require_cache:assert (project/UID).read_bytes()==e[UID]
 assert all(e[g][:4]==b'GDSC' and len(e[g])>16 and e[g]!=e0[g] for g in GDCS)
 assert e[REMAP]==('[remap]\n\npath="res://'+NEW_GDC+'"\n').encode()
 assert e[NEW_GDC][:4]==b'GDSC' and len(e[NEW_GDC])>16
 ids=[];all_can={};proof={}
 for k,b in e.items():
  if not k.endswith('.scn'):continue
  if k not in scenes:
   assert b==e0[k];all_can[k]=expand(b)[0];continue
  c,field=canonical(expand(b)[0]);old=p['scene_proof'][k]
  assert row(c)==old['canonical'] and all(field[x]==old['field'][x] for x in field if x!='node_ids'),k
  if final:assert b==e0[k] and field==old['field'],k
  all_can[k]=c;ids+=field['node_ids'];proof[k]={'raw':row(b),'canonical':row(c),'field':field}
 assert len(ids)==94 and len(set(ids))==94 and len(proof)==36 and len(all_can)==38
 block,order=layout(raw,oldraw,t,e,base,t0,e0)
 incidental=[]
 if final:
  for i in ids:
   needle=struct.pack('<I',i)
   for k,c in all_can.items():assert needle not in c,('scene id reference',k,i)
   for k,b in e.items():
    if k.endswith('.scn'):continue
    hit=b.find(needle)
    if hit>=0:
     assert k.endswith('.ctex') and b==e0[k],('possible scene id reference',k,i)
     incidental.append({'id':i,'path':k,'offset':hit})
  order_hit=lambda x:(x['id'],x['path'],x['offset'])
  assert sorted(incidental,key=order_hit)==sorted(p['incidental_exact_texture_hits'],key=order_hit)
  assert {k for k in e0 if e[k]!=e0[k]}==GDCS|{UID}
 return e,t,proof,incidental,block,order

def apply_donor(project,first,donor,receipt):
 verify_source(project);p,files,oldraw,base,index,t,e=load_donor(donor)
 fresh=first.read_bytes();f,_,proof,_,_,_=inspect(project,fresh,p,oldraw,base,t,e,False)
 cache=project/'.godot/exported/133200997/file_cache';assert cache.is_file() and not cache.is_symlink()
 before=row(cache.read_bytes());known=set();scenes=set(p['scene_proof']);assert len(scenes)==36
 for line in cache.read_text().splitlines():
  src,md5,stamp,dest=line.split('::');assert src.startswith('res://') and src.endswith('.tscn') and dest.startswith('res://.godot/exported/133200997/')
  src=src.removeprefix('res://');dest=dest.removeprefix('res://')
  assert src in S and dest in scenes and dest not in known
  assert hashlib.md5((project/src).read_bytes()).hexdigest()==md5 and int((project/src).stat().st_mtime)==int(stamp)
  known.add(dest)
 exported={k for k in scenes if k.startswith('.godot/exported/')};imported=scenes-exported
 assert len(exported)==10 and len(imported)==26 and all(k.startswith('.godot/imported/') for k in imported)
 assert known==exported,{'missing_exported':sorted(exported-known),'unexpected_exported':sorted(known-exported)}
 for k in scenes:
  x=project/safe(k);assert x.is_file() and not x.is_symlink() and x.read_bytes()==f[k] and row(e[k])==p['entries'][k]
 for k in scenes:
  x=project/safe(k)
  if x.read_bytes()!=e[k]:x.write_bytes(e[k])
  assert x.read_bytes()==e[k]
 assert row(cache.read_bytes())==before;verify_source(project)
 receipt.write_text(json.dumps({'scope':'fresh first official export + 36 exact unchanged Outer guidance generated scenes; new formation helper and two changed bounded view GDC only','first_pack':row(fresh),'generated_rows':{k:row(e[k]) for k in sorted(scenes)},'changed_gdc':{g:row(f[g]) for g in sorted(GDCS)},'new_entries':{k:row(f[k]) for k in sorted(ADDS)},'uid':row(f[UID]),'prior_artifact':N['donor_artifact_id'],'prior_pack':p['pack'],'file_cache_unchanged':before,'first_scene_canonical_exact':True,'publish':False},sort_keys=True,indent=2)+'\n')
def audit(project,official,donor,cache_receipt,out):
 verify_source(project);p,files,oldraw,base,index,t,e=load_donor(donor)
 raw=(official/'index.pck').read_bytes();a,_,proof,hits,block,order=inspect(project,raw,p,oldraw,base,t,e,True)
 cached=json.loads(cache_receipt.read_bytes());reuse=set(proof)
 assert cached['changed_gdc']=={g:row(a[g]) for g in sorted(GDCS)} and cached['generated_rows']=={k:row(a[k]) for k in sorted(reuse)} and cached['prior_artifact']==N['donor_artifact_id']
 assert cached['uid']==row(a[UID]) and cached['new_entries']=={k:row(a[k]) for k in sorted(ADDS)}
 for k in proof:assert (project/k).read_bytes()==a[k]
 assert not any('observer' in k.lower() or 'actual.gd' in k or 'actual.gdc' in k or 'web_qa/' in k or '/tests/' in k.lower() for k in a)
 assert not out.exists();out.mkdir();site=out/'site';site.mkdir()
 official_names=set(x.name for x in official.iterdir() if x.is_file());assert official_names==set(N['official_runtime_names'])
 for k in official_names-{'index.html','index.pck'}:assert (official/k).read_bytes()==files[k],k
 pat=re.compile(r'const GODOT_CONFIG = (\{[^\n]*\});')
 txt=(official/'index.html').read_text();cfgs=pat.findall(txt);assert len(cfgs)==1
 cfg=json.loads(cfgs[0]);assert H(pat.sub('const GODOT_CONFIG = CONFIG;',txt).encode())==N['official_shell_normalized_sha256']
 assert cfg==N['official_shell_config']|{'fileSizes':{'index.pck':len(raw),'index.wasm':len(files['index.wasm'])}}
 shells={}
 for k,b in files.items():
  if k=='index.pck':b=raw
  elif k in p['shells']:
   old=b.decode();oc=json.loads(pat.findall(old)[0]);assert oc['persistentPaths']==[] and oc['args']==p['shells'][k]['args']
   nc=oc|{'fileSizes':cfg['fileSizes']};new=pat.sub('const GODOT_CONFIG = '+json.dumps(nc,separators=(',',':'))+';',old)
   assert pat.findall(new)==[json.dumps(nc,separators=(',',':'))] and pat.sub('const GODOT_CONFIG = '+json.dumps(oc,separators=(',',':'))+';',new)==old and H(old.encode())==p['shells'][k]['sha256']
   b=new.encode();shells[k]={'args':oc['args'],'persistentPaths':[],'same_pck_sha256':H(raw),'sha256':H(b)}
  elif k.startswith('licenses/'):assert row(b)==S[k.removeprefix('licenses/')]
  dest=site/safe(k);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
 assert len(shells)==12 and set(shells)==set(p['shells'])
 rows={k:row((site/k).read_bytes()) for k in files};assert len(rows)==57 and all(rows[k]==p['files'][k] for k in rows if k!='index.pck' and k not in shells)
 z=out/'reference.zip'
 with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zz:
  for k in sorted(rows):
   zi=zipfile.ZipInfo(k,date_time=(2026,12,25,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o644)<<16
   zz.writestr(zi,(site/k).read_bytes(),compresslevel=6)
 with zipfile.ZipFile(z) as zz:assert zz.testzip() is None and {k:row(zz.read(k)) for k in zz.namelist()}==rows
 report={'scope':'R049 bounded military group formation only; fresh official import and first export, second official export with all 36 exact unchanged Outer guidance generated scene donors; two existing changed view GDC plus new helper GDC/remap and UID entry only; all 1168 other old payloads exact, all 38 scenes byte exact, no new game state or licenses; artifact only','source_commit':N['source_commit'],'source_tree':N['source_tree'],'source_count':1179,'entry_count':1173,'uid_count':560,'pack':row(raw),'prior_pack':p['pack'],'added_entries':sorted(ADDS),'changed_old_non_scene':sorted(GDCS|{UID}),'changed_existing_scene_key':None,'changed_gdc':{g:row(a[g]) for g in sorted(GDCS)},'new_gdc':{NEW_GDC:row(a[NEW_GDC])},'new_remap':{REMAP:row(a[REMAP])},'exact_other_entries':1168,'scene_proof':proof,'scene_donor_artifact':N['donor_artifact_id'],'scene_cache_receipt_sha256':H(cache_receipt.read_bytes()),'incidental_exact_texture_hits':hits,'notice_block':block,'notice_order':order,'entries':{k:row(b) for k,b in a.items()},'shells':shells,'files':rows,'archive':row(z.read_bytes()),'formation_model_matrix_sha256':N['formation_model_matrix_sha256'],'formation_native_normal_sha256':N['formation_native_normal_sha256'],'formation_native_close_sha256':N['formation_native_close_sha256'],'formation_hostile_scope_sha256':N['formation_hostile_scope_sha256'],'release_ready':False,'publish':False}
 (out/'reference-audit.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print('R049 formation exact scope, private reference',report['pack'],report['archive'])
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='stage':stage(*map(Path,sys.argv[2:]))
 elif cmd=='verify-source':verify_source(Path(sys.argv[2]))
 elif cmd=='apply-donor':apply_donor(*map(Path,sys.argv[2:]))
 elif cmd=='audit':audit(*map(Path,sys.argv[2:]))
 elif cmd=='donor-proof':
  a,_,_,_,_,_,_=load_donor(Path(sys.argv[2]));print('verified exact prior donor',a['pack'])
 else:raise SystemExit(2)
