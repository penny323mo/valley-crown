#!/usr/bin/env python3
"""Recipe only. No Godot execution; independent actual import by root."""
from pathlib import Path
import hashlib,json,os,re,shutil,sys,tempfile,struct,zstandard
D=Path(__file__).resolve().parent;W=D.parent
def need(v,why):
 if not v:raise ValueError('HOLD '+why)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):
 if h is not None:need(sha(p)==h,'pin '+str(p))
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def scan(p):
 need(p.is_dir(),'project missing')
 out={}
 for f in p.rglob('*'):
  need(not f.is_symlink(),'unauthorized symlink '+str(f))
  if f.is_file():out[f.relative_to(p).as_posix()]=sha(f)
 return out
def split(x):return {k:v for k,v in x.items() if not k.startswith('.godot/')},{k:v for k,v in x.items() if k.startswith('.godot/imported/')}
def immutable(k):
 p=Path(k)
 return p.parts[0] in {'art','ui','audio','fonts'} and p.suffix.lower() in {'.glb','.bin','.png','.jpg','.jpeg','.webp','.ogg','.wav','.ttf','.otf','.woff','.woff2'}
def atomic(dest,src,h):
 fd,tmp=tempfile.mkstemp(prefix='.r321-',dir=dest.parent)
 try:
  with os.fdopen(fd,'wb') as out,src.open('rb') as inp:shutil.copyfileobj(inp,out)
  need(sha(Path(tmp))==h,'atomic bytes '+str(src));os.replace(tmp,dest)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
def md5(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'md5').hexdigest()
def uid_rows(data):
 need(len(data)>=4,'UID cache framing');n=struct.unpack_from('<I',data)[0];need(1<=n<=20000,'bounded actual UID count')
 out={};used=set();at=4
 for _ in range(n):
  need(at+12<=len(data),'UID record header');v,size=struct.unpack_from('<QI',data,at);at+=12
  need(0<size<=8192 and at+size<=len(data),'UID path extent');k=data[at:at+size].decode('utf-8','strict');at+=size
  need(k.startswith('res://') and k not in out and v not in used,'unique actual UID');out[k]=v;used.add(v)
 need(at==len(data),'UID trailing bytes');return out
def exact_font_resource(p,raw):
 data=p.read_bytes();need(data[:4]==b'RSCC' and len(data)<2*1024**2,'actual compressed FontFile resource format')
 mode,block,size=struct.unpack_from('<III',data,4);need(mode==2 and block==4096 and 0<size<2*1024**2,'bounded Godot Zstd resource')
 count=size//block+1;need(16+count*4<=len(data),'bounded font block table')
 lengths=struct.unpack_from(f'<{count}I',data,16);at=16+4*count;out=[]
 for length in lengths:
  need(0<length and at+length<=len(data),'actual font compressed block extent')
  out.append(zstandard.ZstdDecompressor().decompress(data[at:at+length],max_output_size=block));at+=length
 expanded=b''.join(out);need(len(expanded)==size and data[at:]==b'RSCC','actual Godot FontFile framing')
 need(b'FontFile' in expanded[:256] and expanded.count(raw)==1,'exact original OTF payload present in actual imported FontFile')
 return {'actual_imported_type':'FontFile','actual_resource_format':'RSCC Zstd','actual_original_otf_embedded_exact_once':True,'actual_uncompressed_sha256':hashlib.sha256(expanded).hexdigest(),'actual_uncompressed_bytes':len(expanded)}
def validate_new_font(p,k,planned,ni):
 f=p/(k+'.import');t=f.read_text()
 expected='res://'+k;resource=planned['fontdata'];cache=planned['md5'];absolute='res://'+resource
 need(t.count('[remap]')==1 and t.count('[deps]')==1 and re.search(r'(?m)^importer="font_data_dynamic"$',t) and re.search(r'(?m)^type="FontFile"$',t) and re.search(r'(?m)^uid="uid://[a-z0-9]+"$',t),'exact actual font import type/UID')
 need(f'path="{absolute}"' in t and f'source_file="{expected}"' in t and f'dest_files=["{absolute}"]' in t,'exact font source/dest dependency metadata')
 need(resource==f'.godot/imported/{Path(k).name}-{hashlib.md5(expected.encode()).hexdigest()}.fontdata' and cache==resource.removesuffix('.fontdata')+'.md5','exact source-path derived import names')
 d=(p/cache).read_text();need(d==f'source_md5="{md5(p/k)}"\ndest_md5="{md5(p/resource)}"\n\n','actual font import source and destination checksum')
 o=exact_font_resource(p/resource,(p/k).read_bytes())
 o.update({'source_sha256':sha(p/k),'sidecar_sha256':sha(f),'imported_resource_path':resource,'imported_resource_sha256':ni[resource],'imported_md5_path':cache,'imported_md5_sha256':ni[cache]})
 return o
def main():
 need(len(sys.argv)==4 and sys.argv[1] in {'prepare','post-import'},'usage: materialize.py prepare|post-import <independent candidate root> <exact overlay receipt SHA>')
 mode=sys.argv[1];dest=Path(sys.argv[2]).resolve();R=sys.argv[3]
 r=read(D/'source-receipt.json',R);need(R==sha(D/'source-receipt.json') and r['schema']=='vc-r321-r314-reviewed-six-hk-worker-cap-placement-source-only/1' and r['final_sealed'],'exact R321 frozen source receipt');base=Path(r['base']);p=dest/'project'
 need(dest.is_relative_to(W) and dest!=W and not dest.is_relative_to(base.parent) and not base.is_relative_to(dest),'independent scratch destination only')
 bi=read(base.parent/'actual-import-receipt.json',r['base_actual_import_receipt_sha256'])
 need(sha(base.parent/'source-receipt.json')==r['base_source_receipt_sha256'] and bi['source_receipt_sha256']==r['base_source_receipt_sha256'],'actual R314 source receipt pin')
 old=read(base.parent/'actual-full-files.json',r['base_full_files_sha256'])
 old_source=read(base.parent/'actual-source-files.json',r['base_source_files_sha256'])
 old_import=read(base.parent/'actual-import-files.json',r['base_import_files_sha256'])
 target=read(D/'expected-pre-import-full-files.json',r['expected_pre_import_full_files_sha256'])
 ts=read(D/'expected-source-files.json',r['expected_source_files_sha256'])
 ti=read(D/'expected-import-files.json',r['expected_import_files_sha256'])
 changes=r['changed_source'];raw=r['new_immutable_raw']
 need(split(old)==(old_source,old_import) and split(target)==(ts,ti) and old_import==ti and target==old|{k:v['after'] for k,v in changes.items()},'closed source/import ledger')
 for name,h in r['source_component_receipt_pins'].items():read(W/name,h)
 for k,x in changes.items():
  src=W/x['from'];need(old.get(k)==x['before'] and sha(src)==x['after'] and src.stat().st_size==x['bytes'],'overlay bytes '+k)
  if k in raw:need(x['before'] is None and immutable(k) and src.stat().st_dev==base.stat().st_dev and x['after']==raw[k]['sha256'] and x['bytes']==raw[k]['bytes'],'only new exact original raw on same filesystem')
 need(scan(base)==old,'original current actual bytes changed')
 for k,v in r['unchanged_critical_source_pins'].items():need(old[k]==target[k]==v,'critical unchanged '+k)
 for k,v in r['exact_r218_raw_manifest'].items():need(old[k]==target[k]==v,'raw manifest exact '+k)
 need('candidate-layout-balanced-r218.json' in (base/'export_presets.cfg').read_text() and (W/changes['export_presets.cfg']['from']).read_text()==(base/'export_presets.cfg').read_text().replace('ui/fonts/ROYAL-FONT-CREDITS.md','ui/fonts/ROYAL-FONT-CREDITS.md,ui/fonts/R316-TITLE-HK-FONT-CREDITS.md'),'only new explicit OFL title font notice raw export include, original R218 retained')
 need(r['r291_exact_source_dispatch_block_retained'] and r['native_camera_mount_call_retained'],'exact retained native dispatch/camera source scope')
 need(set(r['new_source_paths'])=={k for k,v in changes.items() if v['before'] is None} and set(r['new_source_sidecars'])=={k+'.uid' for k in r['new_source_paths'] if k.endswith('.gd')}|{k+'.import' for k in raw if k.endswith('.otf')},'exact new source and expected UID/font import sidecars')
 need(len(ts)==r['expected_pre_import_source_count'] and len(target)==r['expected_pre_import_full_count'],'exact preimport counts with new source code only')
 for k,x in changes.items():
  if x['before'] is not None or k.endswith('.gd'):need(sha(W/x['patch'])==x['patch_sha256'] and x['exact_forward_inverse'],'exact source patch pin '+k)
  else:need(x.get('patch') is None and x.get('exact_new_original_bytes'),'exact new original asset or credit '+k)
 if mode=='prepare':
  need(not dest.exists() and dest.parent.is_dir(),'destination exists or parent missing')
  need(base.stat().st_dev==dest.parent.stat().st_dev==D.stat().st_dev,'raw hardlinks on one filesystem')
  copies=sum((base/k).stat().st_size for k in old if not immutable(k))
  need(shutil.disk_usage(dest.parent).free>copies+sum(v['bytes'] for k,v in changes.items() if k not in raw)+97*1024*1024,'insufficient disk headroom')
  dest.mkdir();p.mkdir()
  links={};independents={}
  for k,h in old.items():
   src=base/k;dst=p/k;dst.parent.mkdir(parents=True,exist_ok=True)
   if immutable(k):
    need(k not in changes,'changed immutable original cannot share');os.link(src,dst);links[k]=str(src)
   else:
    shutil.copy2(src,dst);need(not os.path.samefile(src,dst),'shared mutable inode');independents[k]=h
  for k,x in changes.items():
   src=W/x['from'];dst=p/k;dst.parent.mkdir(parents=True,exist_ok=True)
   if k in raw:
    need(not dst.exists(),'new raw exists');os.link(src,dst);links[k]=str(src)
   else:atomic(dst,src,x['after'])
  need(scan(p)==target and scan(base)==old,'exact independent candidate or original changed')
  for k,src in links.items():need(os.path.samefile(src,p/k) and sha(p/k)==target[k],'raw inode/pin '+k)
  need(all(not os.path.samefile(base/k,p/k) for k in independents),'mutable copied independently')
  dump(dest/'immutable-link-receipt.json',{'links':links,'independent_count':len(independents),'independent_bytes':copies,'shared_mutable_inode_count':0,'all_imports_independently_copied':True})
  for name,data in [('full',target),('source',ts),('import',ti)]:dump(dest/f'pre-import-{name}-files.json',data)
  dump(dest/'source-receipt.json',{'schema':'vc-r321-integrated-private-source/1','candidate_overlay_receipt_sha256':R,'actual_materialization':True,'actual_import':False,'actual_native':False,'actual_raster':False,'public':False,'source_count':len(ts),'import_count':len(ti),'full_count':len(target),'source_files_sha256':sha(dest/'pre-import-source-files.json'),'import_files_sha256':sha(dest/'pre-import-import-files.json'),'full_files_sha256':sha(dest/'pre-import-full-files.json'),'immutable_link_receipt_sha256':sha(dest/'immutable-link-receipt.json')})
  print('R321_SOURCE_MATERIALIZED',sha(dest/'source-receipt.json'));return
 sr=read(dest/'source-receipt.json');need(sr['candidate_overlay_receipt_sha256']==R and sr['actual_materialization'] and not sr['actual_import'],'exact prepared source')
 for name,h in [('full',r['expected_pre_import_full_files_sha256']),('source',r['expected_source_files_sha256']),('import',r['expected_import_files_sha256'])]:read(dest/f'pre-import-{name}-files.json',h)
 links=read(dest/'immutable-link-receipt.json',sr['immutable_link_receipt_sha256'])
 checks=read(dest/'actual-preimport-check-receipt.json')
 need(checks['schema']=='vc-r321-distinct-exact-direct-check/1' and checks['candidate_overlay_receipt_sha256']==R and checks['actual_all_pass'] and checks['actual_source_sha256']==r['expected_source_files_sha256'] and set(checks['checks'])==set(r['required_direct_parser_checks']),'actual distinct direct parser check required')
 for rel,row in checks['checks'].items():
  need(row['exit']==0 and sha(dest/row['log'])==row['sha256'],'actual direct parser log '+rel)
 log=dest/'actual-import.log';status=dest/'actual-import.exit'
 need(status.read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in log.read_text() and re.search(r'(?m)^\s*(?:SCRIPT ERROR|SHADER ERROR|ERROR):',log.read_text()) is None,'actual clean native import required')
 current=scan(p);ns,ni=split(current)
 need(all(ns.get(k)==h for k,h in ts.items()) and all(ni.get(k)==h for k,h in ti.items()),'no changed prior source or imported cache')
 imported_new={k:v for k,v in ni.items() if k not in ti}
 need(set(imported_new)==set(r['new_imports']),'exact generated font resources/checksum additions only')
 font_closure={k:validate_new_font(p,k,v,ni) for k,v in r['expected_font_import_layout'].items()}
 new={k:v for k,v in ns.items() if k not in ts}
 need(set(new)==set(r['new_source_sidecars']),'unexpected source sidecars '+str(sorted(new)))
 need(len(ns)==r['expected_source_count'] and len(ni)==r['expected_import_count'],'postimport source/import expected counts')
 for k in new:
  if k.endswith('.gd.uid'):need(k[:-4] in ts and re.fullmatch(r'uid://[a-z0-9]+\s*',(p/k).read_text()) is not None,'invalid actual UID '+k)
  else:need(k.removesuffix('.import') in font_closure,'exact generated font source sidecar '+k)
 old_uid=uid_rows((base/'.godot/uid_cache.bin').read_bytes());new_uid=uid_rows((p/'.godot/uid_cache.bin').read_bytes())
 need({k:v for k,v in new_uid.items() if k in old_uid}==old_uid and set(new_uid)-set(old_uid)==set(r['expected_new_uid_cache_paths']),'exact prior UID registrations retained and new script/font entries')
 uid_delta={k:new_uid[k] for k in sorted(set(new_uid)-set(old_uid))}
 for k in old:
  if not immutable(k) and (p/k).exists():need(not os.path.samefile(base/k,p/k),'shared mutable '+k)
 for k,src in links['links'].items():need(os.path.samefile(src,p/k) and sha(p/k)==target[k],'linked original changed')
 need(scan(base)==old,'base changed during import')
 for name,data in [('full',current),('source',ns),('import',ni)]:dump(dest/f'actual-{name}-files.json',data)
 dump(dest/'actual-import-receipt.json',{'schema':'vc-r321-integrated-product-actual-import/1','candidate_overlay_receipt_sha256':R,'source_receipt_sha256':sha(dest/'source-receipt.json'),'actual_import_exit':0,'actual_import_log_sha256':sha(log),'actual_import_exit_sha256':sha(status),'godot_version':'4.6.3.stable.official.7d41c59c4','source_count':len(ns),'import_count':len(ni),'full_count':len(current),'source_files_sha256':sha(dest/'actual-source-files.json'),'import_files_sha256':sha(dest/'actual-import-files.json'),'full_files_sha256':sha(dest/'actual-full-files.json'),'new_source_sidecars':new,'changed_imports':{},'new_imports':imported_new,'actual_new_font_import_closure':font_closure,'actual_new_uid_cache_rows':uid_delta,'shared_mutable_inode_count':0,'actual_native':False,'actual_raster':False,'public':False})
 print('R321_ACTUAL_IMPORT_FROZEN',sha(dest/'actual-import-receipt.json'))
if __name__=='__main__':main()
