from pathlib import Path
import sys,json,hashlib,struct,zipfile,io,re,os
D=Path('/tmp/vc-r32-work/pack');R=Path('/tmp/vc-r32-repo');P=D/'project';R30=R/'webgpu/direct/compatibility-expansion-r30';sys.path.insert(0,str(D/'strict/civic-crossroads-r274b-count-safe-private-official'))
from strict_crossroads_pack import parse,row,H,align16,contiguous_notice_block,canonical,expand,uid_map,uid_raw_records
UID='.godot/uid_cache.bin'; GDC={'frontier_v15_civic_crossroads_product_landscape_view.gdc','frontier_v21_crossroads_webgpu_bridge.gdc'};TARGET='frontier_team_match.gdc'; canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode();prev=json.loads((R30/'qualification.json').read_text());c=json.loads((R30/'cache-application.json').read_text()); source=json.loads((D/'r30-source-manifest.json').read_bytes());assert H(canon(source))==prev['source_manifest_sha256']
assert row((D/'godot').read_bytes())['sha256']==prev['compiler_sha256'];assert row((D/'data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip').read_bytes())==prev['web_template']
with zipfile.ZipFile(D/'donor.zip') as z:
 ab=z.read('reference/reference-audit.json');assert H(ab)=='d24bd2477aff4bff524bef8b4f01fa1f1389a09b3bf40fef8bd0827f156e2926';a=json.loads(ab);iz=z.read('reference/reference.zip');assert row(iz)=={'bytes':66764819,'sha256':'0856f9166f70704c6b8746635530405d34653863c7a7b3fe92782fbb743a94c3'}
 with zipfile.ZipFile(io.BytesIO(iz)) as zz: oldraw=zz.read('index.pck')
assert row(oldraw)==prev['previous'];ob,oi,ot,oe=parse(oldraw);assert {k:row(v) for k,v in oe.items()}==a['entries'];assert len(oe)==1761 and len(uid_map(oe[UID]))==849
N=set(a['notice_order']);assert len(N)==22 and sum(k.endswith('.scn') for k in oe)==46
actual=lambda:{x.relative_to(P).as_posix():row(x.read_bytes()) for x in P.rglob('*') if x.is_file() and '.godot' not in x.relative_to(P).parts}

def apply():
 assert actual()==source
 fresh=(D/'fresh/index.pck').read_bytes();fb,fi,ft,fe=parse(fresh);assert len(fe)==1761 and list(ot)==list(ft) and set(oe)==set(fe)
 assert fe[UID]==oe[UID]==(P/UID).read_bytes(),('uid',row(fe[UID]),row(oe[UID]))
 scenes={k for k in oe if k.endswith('.scn') and oe[k]!=fe[k]};assert scenes==set(c['scene_proof']) and len(scenes)==44
 assert {k for k in oe if oe[k]!=fe[k] and k not in scenes}==GDC
 for k in GDC:assert row(fe[k])==prev['changed_payloads'][k]['new']
 proof={}
 for k in sorted(scenes):
  x,fx=canonical(expand(oe[k])[0]);y,fy=canonical(expand(fe[k])[0]);r=c['scene_proof'][k]
  assert row(x)==r['old_canonical'] and row(y)==r['new_canonical'],(k,row(y),r['new_canonical'])
  assert all(fx[f]==fy[f] for f in fx if f!='node_ids') and fx==r['old_fields'],k
  assert row(oe[k])==r['old_raw']; assert (P/k).read_bytes()==fe[k],k
  if r['special']:
   s=r['special'];src=s['unchanged_exact_source'];assert row((P/src).read_bytes())==source[src]==s['source_row'];assert [i for i,(u,v) in enumerate(zip(x,y)) if u!=v]==s['canonical_diff_offsets'] and all(abs(x[i]-y[i])==1 for i in s['canonical_diff_offsets']);assert len(x)==len(y)
   imp=(P/(src+'.import')).read_text();assert f'source_file="res://{src}"' in imp and f'"res://{k}"' in imp
   meta=(P/k.replace('.scn','.md5')).read_text();assert f'source_md5="{hashlib.md5((P/src).read_bytes()).hexdigest()}"' in meta and f'dest_md5="{hashlib.md5(fe[k]).hexdigest()}"' in meta
  else:assert x==y
  proof[k]={'fresh_raw':row(fe[k]),'baseline_raw':row(oe[k]),'fresh_canonical':row(y),'historic_r30_canonical_exact':True}
 cache=P/'.godot/exported/133200997/file_cache';cachebytes=cache.read_bytes();known=set()
 for line in cachebytes.decode().splitlines():
  src,md5,stamp,dest=line.split('::');assert src.startswith('res://') and dest.startswith('res://');src=src[6:];dest=dest[6:];assert src in source and dest in scenes and dest not in known
  assert hashlib.md5((P/src).read_bytes()).hexdigest()==md5 and int((P/src).stat().st_mtime)==int(stamp);known.add(dest)
 assert known=={k for k in scenes if k.startswith('.godot/exported/')};assert len(known)==18
 for k in scenes:(P/k).write_bytes(oe[k]);assert (P/k).read_bytes()==oe[k]
 assert actual()==source and cache.read_bytes()==cachebytes
 out={'actual_fresh_pack':row(fresh),'scene_proof':proof,'all_44_fresh_canonical_exact_to_r30_recovery_proof':True,'three_typed_mesh_prior_proof_bound_by_exact_canonical_raw':True,'historical_typed_mesh_log':prev['typed_mesh_diff_log'],'source':prev['source_manifest_sha256'],'cache_unchanged':row(cachebytes),'actual_source_unchanged':True,'public':False}
 (D/'cache-rehydration.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('cache rehydration PASS: 44 scene canonical bytes exactly match archived actual R30, 3 typed changes bound; other payloads exact; UID exact; no PCK edits')

def layout(oldraw,newraw,ot,oe,nt,ne):
 ob,oi,_,_=parse(oldraw);nb,ni,_,_=parse(newraw);assert nb==ob and newraw[:32]==oldraw[:32] and newraw[40:nb]==oldraw[40:ob] and list(ot)==list(nt)
 o,oo=contiguous_notice_block(oldraw,ob,ot,oe,N);n,no=contiguous_notice_block(newraw,nb,nt,ne,N);assert o[1]-o[0]==n[1]-n[0] and set(no)==N
 oldoutside=[k for k in sorted(ot,key=lambda k:ot[k]['offset']) if k not in N];newoutside=[k for k in sorted(nt,key=lambda k:nt[k]['offset']) if k not in N];assert oldoutside==newoutside
 assert [k for k in oldoutside if ob+ot[k]['offset']<o[0]]==[k for k in newoutside if nb+nt[k]['offset']<n[0]]
 delta=0
 for k in oldoutside:
  assert nt[k]['offset']==ot[k]['offset']+delta and nt[k]['flags']==ot[k]['flags']==0 and nt[k]['offset_word_position']-ni==ot[k]['offset_word_position']-oi
  delta+=align16(nt[k]['size'])-align16(ot[k]['size'])
 assert ni==oi+delta and len(newraw)==len(oldraw)+delta;cursor=nb
 for k in sorted(nt,key=lambda k:nt[k]['offset']):
  start=nb+nt[k]['offset'];assert start==align16(cursor) and newraw[cursor:start]==bytes(start-cursor);cursor=start+nt[k]['size']
 assert ni==align16(cursor) and newraw[cursor:ni]==bytes(ni-cursor)
 return {'old_notice_order':oo,'new_notice_order':no,'container_exact_delta_offsets':True}

def r30():
 assert actual()==source;raw=(D/'r30/index.pck').read_bytes();nb,ni,nt,ne=parse(raw);assert set(ne)==set(oe) and len(ne)==1761
 assert {k for k in oe if oe[k]!=ne[k]}==GDC
 for k in GDC:assert row(ne[k])==prev['changed_payloads'][k]['new']
 assert ne[UID]==oe[UID] and uid_raw_records(ne[UID])==uid_raw_records(oe[UID])
 for k in N:assert ne[k]==oe[k] and row(ne[k])==source[k]
 out={'reconstructed_r30_pack':row(raw),'historical_r30_pack':prev['pack'],'pack_sha_exact':row(raw)==prev['pack'],'all_1761_payload_rows_exact_to_r30_audit':True,'all_generated_scene_raw_exact':True,'all_notice_raw_exact':True,'uid_raw_exact':True,'source_manifest_sha256':H(canon(source))}|layout(oldraw,raw,ot,oe,nt,ne)
 (D/'r30-reconstruction.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('R30 reconstructed',json.dumps(out))

def r32():
 r30raw=(D/'r30/index.pck').read_bytes();rb,ri,rt,re=parse(r30raw);newraw=(D/'r32/index.pck').read_bytes();nb,ni,nt,ne=parse(newraw);assert len(ne)==len(re)==1761 and set(ne)==set(re)
 assert {k for k in re if re[k]!=ne[k]}=={TARGET};assert ne[UID]==re[UID] and uid_raw_records(ne[UID])==uid_raw_records(re[UID]) and len(uid_map(ne[UID]))==849
 assert ne[TARGET][:4]==b'GDSC' and len(ne[TARGET])>16
 expected=dict(source);old=expected['frontier_team_match.gd'];assert old['sha256']=='99d5308d622873ec554fba8ec2a5ecba9ac896e86f7474a0d84fdaa7e1483751';expected['frontier_team_match.gd']=row((D.parent/'occupancy/frontier_team_match.gd').read_bytes());assert actual()==expected
 ids=[i for v in c['scene_proof'].values() for i in v['old_fields']['node_ids']]
 assert all(struct.pack('<I',i) not in ne[TARGET] for i in ids)
 out={'schema':'vc-r32-local-qualified-native-occupancy-pack/1','status':'PASS_ONE_GDC_ONLY_PRIVATE_RESEARCH','previous':row(r30raw),'historical_previous':prev['pack'],'previous_pack_sha_exact':row(r30raw)==prev['pack'],'pack':row(newraw),'compiler_sha256':prev['compiler_sha256'],'compiler_version':prev['compiler_version'],'web_template':prev['web_template'],'entry_count':len(ne),'changed':[TARGET],'changed_payloads':{TARGET:{'old':row(re[TARGET]),'new':row(ne[TARGET])}},'unchanged_payloads':1760,'scene_count':46,'notice_count':22,'uid_count':849,'uid_raw_exact':True,'all_generated_scene_raw_exact':True,'all_notice_raw_exact':True,'source_rows':len(expected),'source_changed':1,'original_source_manifest_sha256':prev['source_manifest_sha256'],'source_manifest_sha256':H(canon(expected)),'source_delta':{'frontier_team_match.gd':{'old':old,'new':expected['frontier_team_match.gd']}},'public':False,'web_browser_verified':False,'export_exit':0,'export_log':row((D/'r32-export.log').read_bytes())}|layout(r30raw,newraw,rt,re,nt,ne)
 (D/'qualification-r32.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('R32 qualified',json.dumps(out))

if __name__=='__main__':{'apply':apply,'r30':r30,'r32':r32}[sys.argv[1]]()
