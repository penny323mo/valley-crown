#!/usr/bin/env python3
"""Read-only exact payload/source-dependency ledger; no PCK rewrite/runtime."""
from pathlib import Path as P
import collections,hashlib,json,sys
D=P(__file__).resolve().parent;W=D.parent;S=W/'vc-r329-integrated-private-source';ROOT=S/'project';E=W/'vc-r329-split-native-only-export/export-receipt.json';H=P('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
need(sha(H)=='c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db','exact PCK inspector')
sys.path.insert(0,str(H.parent));from inspect_spacing_pck import Pack
PCK=P('/tmp/vc-r329-native-export-artifacts/output/frontier-r329-native-playable-private.pck');p=Pack(PCK);e=json.loads(E.read_text());src=json.loads((S/'actual-source-files.json').read_text());full=json.loads((S/'actual-full-files.json').read_text())
need(sha(E)=='6bdd16da2bac9b4af16c46d3799bef3dab15d663bd728432f6cb70e467741b6a' and p.size==274031748 and sha(PCK)==e['pack_sha256']=='4dd3884007ce5d820bf6c0545cad502fbd6fc85a323d7027f0b04e3398317d55','actual exact current pack')
groups=collections.defaultdict(list)
for n,v in p.entries.items():groups[(v['md5'],v['bytes'])].append(n)
g={k:v for k,v in groups.items() if len(v)>1};verified=[];dup=collections.Counter();raw=collections.defaultdict(list)
def digest(f,n):
 v=p.entries[n];f.seek(v['offset']);h=hashlib.sha256();remaining=v['bytes']
 while remaining:
  b=f.read(min(remaining,1024**2));need(bool(b),'truncated '+n);h.update(b);remaining-=len(b)
 return h.hexdigest()
with PCK.open('rb') as f:
 for (md5,s),names in sorted(g.items()):
  hs=[digest(f,n) for n in names];need(len(set(hs))==1,'actual bytes duplicate group '+str(names))
  verified.append({'bytes_each':s,'sha256':hs[0],'md5':md5,'entries':[{'path':n,'offset':p.entries[n]['offset']} for n in sorted(names)],'potential_extra_payload_bytes':s*(len(names)-1)})
  for n in names[1:]:dup[P(n).suffix]+=s
 for n,v in p.entries.items():
  if not (n.startswith('art/') and n.endswith('.bin')):continue
  h=digest(f,n);need(h==src[n]==full[n],'actual exact raw source bytes '+n)
  raw['/'.join(n.split('/')[:2])].append({'path':n,'bytes':v['bytes'],'sha256':h})
scripts={x.relative_to(ROOT).as_posix():x.read_text(errors='replace') for x in ROOT.rglob('*.gd') if '.godot' not in x.parts and 'proof' not in x.name and 'fixture' not in x.name}
banks=[]
for bank,files in sorted(raw.items(),key=lambda kv:sum(v['bytes'] for v in kv[1]),reverse=True):
 refs={}
 for v in files:
  refs[v['path']]=sorted(k for k,t in scripts.items() if v['path'] in t or P(v['path']).name in t)
 owners=sorted({k for v in refs.values() for k in v}|{k for k,t in scripts.items() if bank+'/' in t})
 banks.append({'bank':bank,'raw_bytes':sum(v['bytes'] for v in files),'files':files,'literal_file_references':refs,'prefix_or_literal_source_owners':{k:sha(ROOT/k) for k in owners},'no_dynamic_dependency_proof':True})
need(len(verified)==85 and sum(dup.values())==15375917 and sum(len(b['files']) for b in banks)==77 and sum(b['raw_bytes'] for b in banks)==181828685 and p.entries['.godot/uid_cache.bin']['bytes']==73815,'exact counts')
forge=next(b for b in banks if b['bank']=='art/native-r121-forge')
need(forge['raw_bytes']==8173751 and len(forge['files'])==3 and all(set(owners)=={'frontier_r121_paid_forge_art.gd'} for owners in forge['literal_file_references'].values()),'exact standalone roof bank names solely forge')
f=scripts['frontier_r121_paid_forge_art.gd'];l=scripts['frontier_r212_native_keep_logistics.gd']
need('ROOF_ROOT="res://art/native-r121-forge/roof/"' in f and 's.kind!="siege_workshop"' in f and 'v.sim.players[v.seat].age!=3' in f and 'not s.done' in f and 'var raw:=FileAccess.get_file_as_bytes(path)' in f and 'ImageTexture.create_from_image(image)' in f,'actual paid AgeIII forge and raw read eligibility')
need('res://art/native-r121-forge/tevy-blacksmith-forge-lod0-standard.glb' in l and 'roof/' not in l and '_material_ready' in l,'keep logistics uses donor GLB not standalone roof bank')
need(not any(n.startswith('art/native-r121-forge/roof/') and not n.endswith(('.bin','.md','.json')) for n in p.entries),'no separate imported roof atlas needed in bank')
j={'schema':'vc-r329-initial-load-bank-source-only-audit/1','actual_export_receipt_sha256':sha(E),'actual_pack_sha256':e['pack_sha256'],'actual_pack_bytes':p.size,'actual_pck_entries':len(p.entries),'source_ledger_sha256':sha(S/'actual-source-files.json'),'actual_duplicate_payload_groups_verified':len(verified),'actual_duplicate_payload_bytes':sum(dup.values()),'duplicate_payload_by_extension':dict(dup),'actual_duplicate_payload_groups':verified,'actual_uid_cache_bin_bytes':73815,'actual_raw_bin_bank_count':len(banks),'actual_raw_bin_bytes':sum(b['raw_bytes'] for b in banks),'actual_raw_bin_count':sum(len(b['files']) for b in banks),'raw_banks':banks,'pilot_forge_roof_bank':{'exact_raw_bytes':forge['raw_bytes'],'exact_files':forge['files'],'sole_literal_raw_name_owner':'frontier_r121_paid_forge_art.gd','forge_source_sha256':sha(ROOT/'frontier_r121_paid_forge_art.gd'),'keep_logistics_source_sha256':sha(ROOT/'frontier_r212_native_keep_logistics.gd'),'actual_source_eligibility':'owned visible completed AgeIII siege_workshop only; no opening raw roof load path demonstrated','native_authority_unchanged':True,'source_only_theoretical_initial_payload_shift_bytes':8173751,'actual_initial_transfer_saving_verified':False},'actual_pack_rewrite':False,'actual_export':False,'actual_browser':False,'actual_phone':False,'public':False}
with (D/'source-receipt.json').open('x') as f:json.dump(j,f,indent=2,sort_keys=True);f.write('\n')
print(sha(D/'source-receipt.json'),len(verified),sum(dup.values()),len(banks),forge['raw_bytes'])
