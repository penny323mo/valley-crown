#!/usr/bin/env python3
"""Exact R246 alternate private host. Source only unless parent explicitly invokes."""
import argparse,base64,hashlib,json,os,pathlib,re,subprocess
D=pathlib.Path(__file__).resolve().parent;W=D.parent;BASE=pathlib.Path('/tmp/vc-r246-native-adoption-stage');SRC=W/'vc-r243-integrated-private-source';EXP=W/'vc-r243-split-native-only-export/export-receipt.json'
BASE_SHA='aa235c9614e6f339afe74af5b75b58a487ea6af3e1fd510902556dd21834131c';EX_SHA='3112b11f6c06a8d9b271a70660dd4d51107ce45e9978036d1e19b40f22764309';PACK='fc48896b217386af213138d194b388e2408b62ebc1551fa61023f5ef72c358ac';SRC_SHA='b0881ebb1c7577e43c6cde7322fb9e18f0fca5d21207f9b381f4472200fc2d2c';IMP_SHA='607bdf399e71eb0049ceb07370759fbd82777ca36fcf244188c376ca3e4450c5';ARG='--r220-native-static-sky-ibl-private';SHADER='b6a2989fee107b1f0b232a02019058d33136f716d509d854b9ead555e9a2b4b6'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def bs(b):return hashlib.sha256(b).hexdigest()
def serial(x):return (json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
def get(p):return json.loads(p.read_bytes())
def need(b,m):
 if not b:raise ValueError(m)
def one(s,a,b):need(s.count(a)==1,'unique exact anchor '+a[:120]);return s.replace(a,b,1)
def sri(b):return 'sha256-'+base64.b64encode(hashlib.sha256(b).digest()).decode()
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--out',type=pathlib.Path,default=pathlib.Path('/tmp/vc-r250-native-ibl-optin-stage'));ap.add_argument('--check-only',action='store_true');a=ap.parse_args();out=a.out
 rp=BASE/'stage-receipt.json';r=get(rp);m=get(BASE/'native-only-manifest.json');e=get(EXP)
 need(sha(rp)==BASE_SHA and sha(EXP)==EX_SHA and sha(SRC/'source-receipt.json')==SRC_SHA and sha(SRC/'actual-import-receipt.json')==IMP_SHA,'exact existing R246/R243 source/import/export')
 need(r['schema']=='vc-r246-native-only-stage-receipt/1' and m['schema']=='vc-r246-private-native-only-stage/1' and r['private'] and not r['public'] and not r['browser'] and r['actual_export_sha256']==EX_SHA and r['actual_current_source_receipt_sha256']==SRC_SHA and r['actual_current_import_receipt_sha256']==IMP_SHA and r['pack_sha256']==m['pack']['sha256']==e['pack_sha256']==PACK and m['pack']['bytes']==265279748,'exact original private closed pack')
 need(e['audit']['actual_current_shader_bytes']['frontier_r220_native_sky_ibl.gdshader']==SHADER and e['audit']['compiled_resources']['compiled_scripts']['frontier_r220_native_sky_ibl.gd']['remap']=='frontier_r220_native_sky_ibl.gdc' and sha(SRC/'project/frontier_r220_native_sky_ibl.gd')=='0f7214e8d2c89fdfb3adf403740f4ab89e4c34f25a48a77275956134f3fbea89','actual prior PCK audit and exact IBL compiled script/shader')
 files=r['files'];need(set(files)=={p.relative_to(BASE).as_posix() for p in BASE.rglob('*') if p.is_file() and p!=rp},'exact base stage closure')
 for k,v in files.items():
  p=BASE/k;need(not p.is_symlink() and p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],'actual base staged '+k)
 flags=m['private_user_args'];need(len(flags)==14 and len(set(flags))==14 and ARG not in flags and '--r210-native-msaa2-private' not in flags and '--r126-native-quality-private' in flags and '--r161-native-clarity-private' in flags and m['optional_r220_ibl_default_off'] and m['optional_r210_msaa_default_off'],'exact ordinary flags, native default remains off')
 old_guard='JSON.stringify(m.private_user_args)===JSON.stringify(['+','.join(repr(f) for f in flags)+'])';new_flags=flags+[ARG]; new_guard='JSON.stringify(m.private_user_args)===JSON.stringify(['+','.join(repr(f) for f in new_flags)+'])'
 m['schema']='vc-r250-private-native-only-stage/1';m['private_user_args']=new_flags;m['private_r220_ibl_explicit_optin_enabled']=True;m['optional_r220_ibl_default_off']=False;m['native_source_default_r220_ibl_off']=True;m['actual_r220_native_ibl_runtime_proven']=False;m['private_ibl_prior_stage_sha256']=BASE_SHA
 mb=serial(m);old_boot=(BASE/'runtime/native-only-boot.mjs').read_bytes();b=old_boot.decode();b=one(b,old_guard,new_guard);b=one(b,"const MANIFEST_SHA='"+r['manifest_sha256']+"',MANIFEST_BYTES="+str(files['native-only-manifest.json']['bytes']),"const MANIFEST_SHA='"+bs(mb)+"',MANIFEST_BYTES="+str(len(mb)));b=b.replace('R246','R250').replace('r246','r250');need('R246' not in b and 'r246' not in b and b.count(ARG)==1 and b.index(new_guard)<b.index("args:['--main-pack',p.path,'--',...m.private_user_args]"),'complete exact host version and guard');bb=b.encode()
 old_entry=r['entry'];entry=old_entry.replace('r246','r250');h=(BASE/old_entry).read_text();h=one(h,sri(old_boot),sri(bb));h=one(h,'r246-native-config','r250-native-config');hb=h.encode();need(sri((BASE/m['engine_glue']['path']).read_bytes()) in h,'same engine SRI actual')
 # Host/engine/PCK/wasm/no-input runtime unchanged. New files only boot, tiny manifest, HTML, receipt.
 updates={'native-only-manifest.json':mb,'runtime/native-only-boot.mjs':bb,entry:hb}
 rf={k:v for k,v in files.items() if k not in updates and k!=old_entry};rf.update({k:{'bytes':len(v),'sha256':bs(v)} for k,v in updates.items()})
 r.update({'schema':'vc-r250-native-only-stage-receipt/1','entry':entry,'files':rf,'manifest_sha256':bs(mb),'actual_ibl_optin_prior_stage_sha256':BASE_SHA,'actual_ibl_optin_only_added_user_arg':ARG,'actual_ibl_optin_boot_sha256':bs(bb),'actual_ibl_native_shader_sha256':SHADER,'actual_ibl_runtime_proven':False,'actual_raster_verified':False,'actual_artifact_transfer_mode':'same_filesystem_hardlink','public':False,'browser':False});rb=serial(r)
 subprocess.run(['node','--input-type=module','--check'],input=bb,check=True)
 need(not out.exists() and out.parent.resolve()==pathlib.Path('/tmp') and BASE.stat().st_dev==out.parent.stat().st_dev,'fresh same-filesystem /tmp stage only')
 if not a.check_only:
  out.mkdir();
  for k in rf:
   p=out/k;p.parent.mkdir(parents=True,exist_ok=True)
   if k in updates:p.write_bytes(updates[k])
   else:os.link(BASE/k,p)
  (out/'stage-receipt.json').write_bytes(rb)
  need(all((out/k).stat().st_size==v['bytes'] and sha(out/k)==v['sha256'] for k,v in rf.items()) and sha(rp)==BASE_SHA,'actual derived closure, original untouched')
 print(json.dumps({'actual_staged':not a.check_only,'stage_sha256':bs(rb),'manifest_sha256':bs(mb),'boot_sha256':bs(bb),'entry':entry,'source_receipt_sha256':SRC_SHA,'import_receipt_sha256':IMP_SHA,'pack_sha256':PACK,'new_flags':new_flags,'actual_browser':False,'out':str(out)},sort_keys=True))
if __name__=='__main__':main()
