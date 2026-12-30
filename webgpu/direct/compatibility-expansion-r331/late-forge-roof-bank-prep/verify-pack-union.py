#!/usr/bin/env python3
"""Future exact private main+companion byte audit; no generation or runtime."""
import argparse,hashlib,json,sys
from pathlib import Path as P
D=P(__file__).resolve().parent;W=D.parent;H=P('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
BASE=P('/tmp/vc-r329-native-export-artifacts/output/frontier-r329-native-playable-private.pck')
AUDIT=W/'vc-r329-initial-load-banks-prep/source-receipt.json'
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def entry_sha(p,n):
 v=p.entries[n];h=hashlib.sha256();remain=v['bytes']
 with p.path.open('rb') as f:
  f.seek(v['offset'])
  while remain:
   b=f.read(min(remain,1024**2));need(bool(b),'truncated '+n);h.update(b);remain-=len(b)
 return h.hexdigest()
def run(main_path,bank_path,actual_receipt_path,expected_receipt_sha,pin_path):
 need(sha(H)=='c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db','exact PCK inspector')
 need(sha(BASE)=='4dd3884007ce5d820bf6c0545cad502fbd6fc85a323d7027f0b04e3398317d55' and sha(AUDIT)=='10b6f033710362b9b7fd62bc912b66dad47f6940064248aad9f11de360d1a937','exact baseline/audit')
 need(sha(actual_receipt_path)==expected_receipt_sha,'separate qualified actual future export receipt')
 r=json.loads(actual_receipt_path.read_text());need(r.get('actual_export') and not r.get('public') and r.get('pack_sha256')==sha(main_path),'future actual exact private main export')
 sys.path.insert(0,str(H.parent));from inspect_spacing_pck import Pack
 base,main,bank=map(Pack,[BASE,main_path,bank_path])
 a=json.loads(AUDIT.read_text());raw={x['path']:x for x in a['pilot_forge_roof_bank']['exact_files']}
 need(set(bank.entries)==set(raw),'official companion exactly three original raw paths')
 need(not set(bank.entries)&set(main.entries),'exact union no same path conflict')
 need(8173751<bank.size<=9*1024**2,'bounded bank package')
 banksha=sha(bank_path);need(bank_path.name=='forge-roof-'+banksha+'.pck','digest companion filename')
 pt=pin_path.read_text();need('const PACK_SHA: String = "'+banksha+'"' in pt and 'const PACK_BYTES: int = '+str(bank.size) in pt,'native exact pin source')
 old=set(base.entries);new=set(main.entries);removed=old-new;added=new-old
 expected_added={'frontier_r331_forge_roof_bank.gdc','frontier_r331_forge_roof_bank.gd.remap','frontier_r331_forge_roof_bank_pin.gdc','frontier_r331_forge_roof_bank_pin.gd.remap'}
 allowed_changed={'frontier_r121_paid_forge_art.gdc','.godot/uid_cache.bin'}
 need(removed==set(raw) and added==expected_added,'exact intended logical path delta only')
 changed=[]
 for n in sorted(old):
  target=bank if n in raw else main
  h=entry_sha(target,n);expected=entry_sha(base,n)
  if n in raw:need(h==expected==raw[n]['sha256'] and target.entries[n]['bytes']==raw[n]['bytes'],'retained original raw bytes '+n)
  elif h!=expected:
   need(n in allowed_changed,'unexpected changed prior payload '+n);changed.append(n)
 need(set(changed)==allowed_changed,'exact compiled/UID changes, no other source/resource')
 print(json.dumps({'schema':'vc-r331-private-forge-bank-union-proof/1','main_sha256':sha(main_path),'main_bytes':main.size,'bank_sha256':banksha,'bank_bytes':bank.size,'complete_logical_union_verified':True,'unchanged_old_payload_count':len(old)-len(changed),'relocated_raw_exact':raw,'changed_compiled_or_uid':changed,'new_compiled_paths':sorted(added),'actual_browser':False,'actual_phone':False,'public':False},sort_keys=True))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('main',type=P);a.add_argument('bank',type=P);a.add_argument('actual_export_receipt',type=P);a.add_argument('actual_export_receipt_sha');a.add_argument('sealed_native_pin',type=P);v=a.parse_args();run(v.main,v.bank,v.actual_export_receipt,v.actual_export_receipt_sha,v.sealed_native_pin)
