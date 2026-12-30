#!/usr/bin/env python3
"""Create source-only split storage recipe from one exact version-bound recipe.
No export, runtime, browser, network or deletion. Actual export remains explicit.
"""
import argparse,pathlib as P,hashlib,shutil
D=P.Path(__file__).resolve().parent;W=D.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(ok,why):
 if not ok:raise ValueError(why)
def replace(t,a,b):
 need(t.count(a)==1,'exact source anchor: '+a[:110]);return t.replace(a,b,1)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('recipe',type=P.Path);ap.add_argument('--recipe-sha',required=True);ap.add_argument('--out',type=P.Path,required=True);a=ap.parse_args()
 src=a.recipe.resolve();d=a.out.absolute();need(src.parent.parent==W and d.parent==W and not d.exists() and sha(src)==a.recipe_sha,'exact frozen recipe source and fresh workspace destination')
 files=['host.template.mjs','native-only-boot.template.mjs','proof_r94_art_clarity.gd','r161-canvas-budget.mjs','r65-frame-attest.mjs','wait-current-four-native-aim-r90.mjs','frozen-pins.json']
 need(all((src.parent/n).is_file() for n in files),'exact required recipe support files')
 t=src.read_text()
 t=replace(t,'def export(out):',r'''SPLIT_SCHEMA='vc-private-native-split-storage/1'
TMP=pathlib.Path('/tmp').resolve()
def _direct_tmp_dir(p):
 p=p.absolute();need(p.parent==TMP and p.name.startswith('vc-r') and p.resolve()==p and not p.is_symlink(),'explicit direct authorized /tmp artifact/stage directory')
 return p
def _storage_record(out):
 f=out/'split-output-location.json';need(f.is_file() and not f.is_symlink(),'actual split output location ledger')
 j=get(f);need(j['schema']==SPLIT_SCHEMA and j['control_root']==str(out.absolute()) and j['source_receipt_sha256']==SRC_SHA and j['import_receipt_sha256']==IMPORT_SHA and j['actual_artifact_root_device']==_direct_tmp_dir(pathlib.Path(j['artifact_root'])).stat().st_dev and j['actual_control_root_device']==out.stat().st_dev,'exact split storage lineage')
 root=_direct_tmp_dir(pathlib.Path(j['artifact_root']));need(root.is_dir() and (root/'output').is_dir() and (root/'output').resolve()==root/'output','actual closed artifact location')
 return root/'output',sha(f),j
def artifact_dir(out):return _storage_record(out)[0]
def fresh_stage(p,copy_bytes):
 p=p.absolute();need(p.parent in (W,TMP) and p.name.startswith('vc-r') and p.resolve()==p and not p.exists(),'fresh explicit workspace or /tmp private stage')
 need(shutil.disk_usage(p.parent).free>=copy_bytes+64*1024**2,'private stage space guard')
 p.mkdir();return p
def export(out,artifact_root):''')
 t=replace(t,"out=fresh(out,copied_bytes+output_reserve+Z.stat().st_size)",r'''# Independently reserve each filesystem BEFORE allocating either.
 artifact_root=_direct_tmp_dir(artifact_root)
 need(not artifact_root.exists(),'fresh explicit /tmp artifact destination, no overwrite')
 need(artifact_root.parent.stat().st_dev!=W.stat().st_dev,'distinct output filesystem required')
 # New exact raw paths beyond previous actual pack conservatively included
 # in output reserve; actual export receipt records true byte size only.
 output_reserve+=sum((base/k).stat().st_size for k in r if k.startswith('art/') and k not in get(PRIOR_SOURCE/'actual-source-files.json')) if 'PRIOR_SOURCE' in globals() else 0
 need(shutil.disk_usage(TMP).free>=output_reserve+128*1024**2,'actual /tmp output headroom')
 out=fresh(out,copied_bytes+Z.stat().st_size)
 artifact_root.mkdir();(artifact_root/'output').mkdir()
 write(out/'split-output-location.json',{'schema':SPLIT_SCHEMA,'control_root':str(out),'artifact_root':str(artifact_root),'source_receipt_sha256':SRC_SHA,'import_receipt_sha256':IMPORT_SHA,'actual_control_root_device':out.stat().st_dev,'actual_artifact_root_device':artifact_root.stat().st_dev,'reserved_output_bytes':output_reserve,'actual_public':False})''')
 t=replace(t,"for name in ['data','cache','config','output']:(out/name).mkdir()","for name in ['data','cache','config']:(out/name).mkdir()")
 # All existing file references are redirected to verified actual artifact
 # location, no symlink or copied receipt pretending the bytes are local.
 need(t.count("(out/'output')")>=2,"expected exact output-dir anchors")
 t=t.replace("(out/'output')","artifact_dir(out)").replace("out/'output'/","artifact_dir(out)/").replace("ex/'output'/","artifact_dir(ex)/")
 t=replace(t,"write(out/'export-receipt.json',q);print(sha(out/'export-receipt.json'))","q['split_output_location_sha256']=_storage_record(out)[1];q['artifact_storage_scope']='actual_tmp_output_workspace_independent_source';write(out/'export-receipt.json',q);print(sha(out/'export-receipt.json'))")
 t=replace(t,"need((out/'export.exit').read_text().strip()=='0' and sha(out/'export.log')==q['raw_sha256'],'actual clean export process receipt')","need((out/'export.exit').read_text().strip()=='0' and sha(out/'export.log')==q['raw_sha256'] and q['split_output_location_sha256']==_storage_record(out)[1],'actual clean export process receipt and exact artifact location')")
 t=replace(t,"out=fresh(out,8*1024**2);(out/'runtime').mkdir()",r'''out=out.absolute();source_artifacts=artifact_dir(ex)
 transfer_copy=sum(r['bytes'] for n,r in q['files'].items() if not n.endswith('.html')) if source_artifacts.stat().st_dev!=out.parent.stat().st_dev else 0
 out=fresh_stage(out,transfer_copy+8*1024**2);(out/'runtime').mkdir()''')
 t=replace(t,"dst=out/(pack if n.endswith('.pck') else n);os.link(artifact_dir(ex)/n,dst);need(row(dst)==r,'actual immutable exported artifact link, no duplicate transfer or mutation')",r'''srcfile=source_artifacts/n;dst=out/(pack if n.endswith('.pck') else n)
  need(row(srcfile)==r and not srcfile.is_symlink(),'actual exact original exported file')
  if srcfile.stat().st_dev==out.stat().st_dev:
   os.link(srcfile,dst);need(os.path.samefile(srcfile,dst),'actual same-filesystem immutable hardlink')
  else:
   shutil.copy2(srcfile,dst);need(not os.path.samefile(srcfile,dst),'actual independently copied cross-filesystem output')
  need(row(dst)==r and row(srcfile)==r,'actual source and stage exact byte identity')''')
 t=replace(t,"'actual_export_sha256':exsha,'actual_native_art_proof_sha256':psha","'actual_export_sha256':exsha,'actual_split_output_location_sha256':_storage_record(ex)[1],'actual_artifact_transfer_mode':'verified_copy' if transfer_copy else 'same_filesystem_hardlink','actual_native_art_proof_sha256':psha")
 t=replace(t,"e=sp.add_parser('export');e.add_argument('out',type=pathlib.Path)","e=sp.add_parser('export');e.add_argument('out',type=pathlib.Path);e.add_argument('--artifact-root',type=pathlib.Path,required=True)")
 t=replace(t,"elif a.action=='export':export(a.out)","elif a.action=='export':export(a.out,a.artifact_root)")
 d.mkdir()
 for n in files:shutil.copyfile(src.parent/n,d/n)
 (d/'recipe.py').write_text(t)
 print(d,sha(d/'recipe.py'))
if __name__=='__main__':main()
