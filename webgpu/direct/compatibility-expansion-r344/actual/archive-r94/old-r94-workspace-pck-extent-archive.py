#!/usr/bin/env python3
"""Copy-only exact historical R94 local PCK archive; explicit independent verify and separate retirement/restore optional, never remote."""
import argparse,hashlib,importlib.util,json,os,pathlib as P,shutil,stat,sys
D=P.Path(__file__).resolve().parent;W=D.parent
TARGET=W/'vc-r94-native-only-stage/frontier-r94-native-playable-private-f7a636a958e36a81da60dc74b769fdd76faea0a83de54d414eeeef10ee1bdce0.pck'
REF=W/'vc-r113-native-only-export/output/frontier-r113-native-playable-private.pck';TARGET_SHA='f7a636a958e36a81da60dc74b769fdd76faea0a83de54d414eeeef10ee1bdce0';TARGET_BYTES=111513352;TARGET_INODE=317958;TARGET_ALLOC=111517696;REF_SHA='7fb677178d031b25d9232e37737d3506d45cc8f45a0ea163b5a5d7cfe1190c58';REF_BYTES=185951464
OUT=D/'archived-r94-pck-exact-extents';LIT_MAX=8*1024**2;TOTAL_MAX=12*1024**2
H=D/'old-r100-workspace-pck-extent-archive.py';H_SHA='211a9ad8133cc7eca154d62696e13e3c0fad21d3dab6f358064f32859b36e069';
def need(x,m):
 if not x:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
need(sha(H)==H_SHA,'exact existing reference verifier');spec=importlib.util.spec_from_file_location('r100_ref',H);base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
read=base.read;write=base.write;row=base.row;read_chunks=base.read_chunks;compare=base.compare
EX=W/'vc-r94-native-only-export';ST=W/'vc-r94-native-only-stage';SRC=W/'vc-r94-four-art-clarity-source';NAT=W/'vc-r94-four-art-clarity-proof';BR=W/'vc-r94-native-only-browser-proof'
FIXED={EX/'export-receipt.json':'a39b2751bda6365402f3be848faaddc6b8dfaa08a9a8c50c5c05463ce5c2fa5e',ST/'stage-receipt.json':'492f18932dfb48b05efd183f530be39dc0528c78dd728359a19d4d8eb7baff03',SRC/'source-receipt.json':'2ccdcdc189c5f360ff0f1bf3cb19edb90e3382f0c9e9a408f6a4c9f455a4d1c9',ST/'native-only-manifest.json':'c348e10384655d260775cec967ef32a3c5d029f63cf70289332e063cc7849542',EX/'duplicate-output-reconstruction.json':'1b2fa94b971df54252fd6e223d2a386a63295b7cd7d69c07d2e0417c250a63ce',EX/'export.log':'caabc021229b004fa652e80d82e0271cb1f5d66466fd3ce1d8d9c57e05fa2b0e',NAT/'actual-native-receipt.json':'c5a53fae28d76a365449ace908636920aafaa56087d536ffcb917c6615929b30',NAT/'actual-native-r95-receipt.json':'3847896bef59f0030ad66aa84f320167c04b1d0dc3eb47c33076a977921f328a',BR/'receipt.json':'71ce9c6a776db48bf684896f55dae795ec1fcf4933fbb1865a1ece76bbcd0dbf',BR/'actual-art-crop-comparison.json':'64abaaee247bff032da420760666af2cae452ea92bc1f7c0541058713d8a3bac',BR/'reduced-actual-native-art-and-touch-pass.json':'cff716f6da3d60dc246dd30369c8f004379dd0c3b70d9c87c42ef701590293c2',BR/'01-before-r92-real-crop.png':'ef5664b7ce34839103e91ec7194499c4fbc634a70d285cf06c607db65e4ea374',BR/'02-after-r94-real-crop.png':'f4e4e51c30b6056b1bcd238b4b18218affe97ea4ba767f98d1d3a0d670182fd6',BR/'actual-r94-native-art-clarity-battle.png':'b406b01d9dc7f00a7f877f64a3d760c95aa8cbdc57d4d43af0f51f80415af584'}
def exact_file(q,e):need(q.is_file() and not q.is_symlink() and q.stat().st_size==e['bytes'] and sha(q)==e['sha256'],'exact known bytes '+str(q))
def evidence(require_target=True,orig_inode=True):
 need(all(p.is_file() and not p.is_symlink() and sha(p)==h for p,h in FIXED.items()),'exact historical receipt and screenshot pins');files=set(FIXED)
 e=read(EX/'export-receipt.json');s=read(ST/'stage-receipt.json');j=read(SRC/'source-receipt.json');b=read(BR/'receipt.json');d=read(EX/'duplicate-output-reconstruction.json');n=read(NAT/'actual-native-r95-receipt.json');n0=read(NAT/'actual-native-receipt.json')
 need(e['actual_export'] and not e['public'] and e['pack_sha256']==s['pack_sha256']==b['pack_sha256']==TARGET_SHA and e['source_receipt_sha256']==FIXED[SRC/'source-receipt.json']==n['source_receipt_sha256']==n0['source_receipt_sha256'] and e['raw_sha256']==FIXED[EX/'export.log'],'historical actual lineage')
 need(s['actual_export_sha256']==d['actual_export_receipt_sha256']==FIXED[EX/'export-receipt.json'] and s['manifest_sha256']==FIXED[ST/'native-only-manifest.json'] and b['stage_sha256']==d['actual_stage_receipt_sha256']==FIXED[ST/'stage-receipt.json'] and b['screenshot']['sha256']==FIXED[BR/b['screenshot']['path']],'old exact browser stage/dup output')
 need(s['actual_native_art_proof_sha256']==FIXED[NAT/'actual-native-r95-receipt.json'] and n['runtime_log_sha256']==sha(NAT/'native-r95.log') and n['check_log_sha256']==sha(NAT/'check-r95.log') and n0['runtime_log_sha256']==sha(NAT/'native.log') and n0['check_only_log_sha256']==sha(NAT/'check.log'),'native raw proof linkage')
 for k in ('source','import','full'):
  p=SRC/(k+'-files.json');need(sha(p)==j[k][1] and len(read(p))==j[k][0],'exact older source/import/full ledger');files.add(p)
 for x in d['artifacts']:
  removed=EX/'output'/x['removed_duplicate_output_name'];saved=ST/x['preserved_exact_stage_path'];need(not removed.exists(),'historical duplicate remains absent')
  need(e['files'][removed.name]==s['files'][saved.name]=={k:x[k] for k in ('bytes','sha256')},'exact historic reconstruction map');
  if saved!=TARGET:exact_file(saved,{'bytes':x['bytes'],'sha256':x['sha256']});files.add(saved)
 for k,x in e['files'].items():
  q=EX/'output'/k
  if q.exists():exact_file(q,x);files.add(q)
  else:need(k in [z['removed_duplicate_output_name'] for z in d['artifacts']],'only prior mapped duplicate absent')
 for k,x in s['files'].items():
  q=ST/k
  if q==TARGET:need(x=={'bytes':TARGET_BYTES,'sha256':TARGET_SHA},'target receipt exact')
  else:exact_file(q,x);files.add(q)
 for fold in (BR,NAT):
  files.update(x for x in fold.iterdir() if x.is_file() and not x.is_symlink())
 for x in [EX/'export.exit',W/'vc-r94-native-only-export-worker.log',W/'vc-r94-native-only-browser-worker.log']:
  need(x.is_file() and not x.is_symlink(),'old process evidence');files.add(x)
 if require_target:
  q=row(TARGET);need(q['bytes']==TARGET_BYTES and q['sha256']==TARGET_SHA and q['links']==1 and q['mode']==420 and (not orig_inode or (q['inode']==TARGET_INODE and q['allocated_bytes']==TARGET_ALLOC)),'single exact remaining historical stage pack only')
 return {str(x):sha(x) for x in sorted(files)}
def proc_guard():
 dirs=[str(EX),str(ST),str(BR),str(REF.parent),str(REF.parent.parent),str(base.paths('113')[1].parent)];seen=0;hits=[]
 for p in P.Path('/proc').iterdir():
  if not p.name.isdecimal() or int(p.name) in (os.getpid(),os.getppid()):continue
  try:
   vals=[os.readlink(p/'cwd'),(p/'cmdline').read_bytes().decode('utf-8','replace')]
   for f in (p/'fd').iterdir():
    try:vals.append(os.readlink(f))
    except OSError:pass
   try:vals.append((p/'maps').read_text(errors='replace'))
   except OSError:pass
   seen+=1
   if any(d in x for d in dirs for x in vals):hits.append(int(p.name))
  except OSError:pass
 need(not hits,'visible process uses old artifact '+str(hits));return seen
def reconstruct(m,sink=None):
 need(sha(REF)==REF_SHA and REF.stat().st_size==REF_BYTES and sha(OUT/'literals.bin')==m['literal_sha256'],'exact R113 reference and literals');whole=hashlib.sha256();outpos=litpos=0
 with REF.open('rb') as ref,(OUT/'literals.bin').open('rb') as lit:
  for kind,at,n,start,dig in m['extents']:
   need(at==outpos and n>0 and kind in ('R','L'),'contiguous R94 extent')
   if kind=='L':need(start==litpos and start+n<=m['literal_bytes'],'literal bound');litpos+=n
   else:need(0<=start and start+n<=REF_BYTES,'reference bound')
   hh=hashlib.sha256()
   for b in read_chunks(ref if kind=='R' else lit,start,n):hh.update(b);whole.update(b);sink and sink.write(b)
   need(hh.hexdigest()==dig,'actual per-extent match');outpos+=n
 need(outpos==TARGET_BYTES and litpos==m['literal_bytes'] and whole.hexdigest()==TARGET_SHA,'full inverse stream exact');return {'sha256':whole.hexdigest(),'bytes':outpos,'literal_bytes':litpos,'extent_count':len(m['extents'])}
def archive():
 need(not OUT.exists() and shutil.disk_usage(W).free>=TOTAL_MAX+64*1024**2,'fresh archival room');ev=evidence();rev=base.evidence('113');nproc=proc_guard();need(sha(base.HELP)==base.HELP_SHA,'exact pack interpreter');sys.path.insert(0,str(base.HELP.parent));from inspect_spacing_pck import Pack
 old=Pack(TARGET);ref=Pack(REF);lookup={(r['bytes'],r['md5']):r for r in ref.entries.values()};OUT.mkdir();litp=OUT/'literals.bin';ext=[];at=lpos=0
 with TARGET.open('rb') as a,REF.open('rb') as b,litp.open('xb') as lit:
  def literal(n):
   nonlocal at,lpos
   if n==0:return
   need(n>0 and lpos+n<=LIT_MAX,'literal cap and coverage');hh=hashlib.sha256()
   for data in read_chunks(a,at,n):lit.write(data);hh.update(data)
   ext.append(['L',at,n,lpos,hh.hexdigest()]);at+=n;lpos+=n
  for name,r in sorted(old.entries.items(),key=lambda x:x[1]['offset']):
   if not r['bytes']:continue
   need(r['offset']>=at,'nonoverlap old pack extent');literal(r['offset']-at);q=lookup.get((r['bytes'],r['md5']));dig=compare(a,b,at,q['offset'],r['bytes']) if q else None
   if dig:ext.append(['R',at,r['bytes'],q['offset'],dig]);at+=r['bytes']
   else:literal(r['bytes'])
  literal(TARGET_BYTES-at)
 m={'schema':'vc-older-r94-stage-reference-extent-archive/1','target_sha256':TARGET_SHA,'target_bytes':TARGET_BYTES,'target_paths':[str(TARGET)],'target_path_rows':{str(TARGET):row(TARGET,False)},'existing_export_duplicate_absent_preserved':True,'reference_sha256':REF_SHA,'reference_path':str(REF),'reference_bytes':REF_BYTES,'literal_sha256':sha(litp),'literal_bytes':lpos,'extents':ext,'preserved_evidence_sha256':ev,'reference_evidence_sha256':rev,'visible_processes_scanned':nproc,'source_or_remote_changed':False,'public':False}
 write(OUT/'manifest.json',m);need(litp.stat().st_size+(OUT/'manifest.json').stat().st_size<=TOTAL_MAX,'total archive cap');r=reconstruct(m);need(evidence()==ev and base.evidence('113')==rev,'all evidence/reference unchanged after copy');write(OUT/'archive-receipt.json',{'schema':'vc-r94-exact-extent-archive-proof/1','manifest_sha256':sha(OUT/'manifest.json'),'literal_sha256':sha(litp),'stream_reconstruction':r,'full_original_retained':True,'retired':False,'public':False});print(sha(OUT/'archive-receipt.json'),r)
def verify(pin,require=True,orig_inode=True):
 a=read(OUT/'archive-receipt.json');m=read(OUT/'manifest.json');need(sha(OUT/'archive-receipt.json')==pin and sha(OUT/'manifest.json')==a['manifest_sha256'] and m['target_paths']==[str(TARGET)] and m['target_sha256']==TARGET_SHA and m['reference_path']==str(REF) and m['reference_sha256']==REF_SHA,'exact archive approval pin and fixed scope');r=reconstruct(m);need(r==a['stream_reconstruction'] and evidence(require,orig_inode)==m['preserved_evidence_sha256'] and base.evidence('113')==m['reference_evidence_sha256'],'independent exact archive/evidence verification');return m,r
def retire(pin):
 m,r=verify(pin);need(not(OUT/'retirement-receipt.json').exists() and row(TARGET,False)==m['target_path_rows'][str(TARGET)],'one separately approved exact path retirement');count=proc_guard();before=shutil.disk_usage(W).free;need(TARGET.stat().st_ino==TARGET_INODE,'late inode fence');TARGET.unlink();after=shutil.disk_usage(W).free;need(not TARGET.exists() and evidence(False)==m['preserved_evidence_sha256'] and base.evidence('113')==m['reference_evidence_sha256'],'only stage pack retired, all evidence and R113 intact');write(OUT/'retirement-receipt.json',{'schema':'vc-r94-stage-pack-retirement/1','archive_receipt_sha256':pin,'retired_paths':[str(TARGET)],'actual_workspace_available_before':before,'actual_workspace_available_after':after,'actual_workspace_available_delta':after-before,'visible_processes_scanned':count,'public':False});print(sha(OUT/'retirement-receipt.json'))
def restore(pin):
 m,r=verify(pin,False);need((OUT/'retirement-receipt.json').is_file() and not TARGET.exists() and shutil.disk_usage(W).free>=TARGET_ALLOC+64*1024**2,'explicit absent original restore headroom');count=proc_guard();tmp=TARGET.with_suffix('.pck.exact-restore-tmp');need(not tmp.exists(),'fresh temporary restore')
 with tmp.open('xb') as f:reconstruct(m,f)
 old=m['target_path_rows'][str(TARGET)];need(sha(tmp)==TARGET_SHA and tmp.stat().st_size==TARGET_BYTES,'actual restored complete pack');os.chmod(tmp,old['mode']);os.utime(tmp,ns=(old['mtime_ns'],old['mtime_ns']));os.replace(tmp,TARGET);need(evidence(True,False)==m['preserved_evidence_sha256'],'all old evidence intact and exact stage pack restored');write(OUT/'restore-receipt.json',{'schema':'vc-r94-stage-pack-restore/1','archive_receipt_sha256':pin,'reconstruction':r,'new_inode':TARGET.stat().st_ino,'visible_processes_scanned':count,'public':False});print(sha(OUT/'restore-receipt.json'))
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('phase',choices=['archive','verify','retire','restore']);a.add_argument('--approved-archive-sha');x=a.parse_args()
 if x.phase=='archive':archive()
 elif x.phase=='verify':print(verify(x.approved_archive_sha)[1])
 elif x.phase=='retire':retire(x.approved_archive_sha)
 else:restore(x.approved_archive_sha)
