#!/usr/bin/env python3
"""Prepare the exact paired original 2K wood auxiliaries. Default command is read-only plan.
The explicit copy command is intended only after the root's storage guard authorizes it.
No source/runtime project, imported cache, export, registry, or remote is modified.
"""
from __future__ import annotations
import argparse,hashlib,json,os,shutil,stat
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent; W=D.parent
SEALED='5d9aa20b849a2e387f93812d51ba8704123c09bf1c8aeb8fecf79c1e75b64873'
TARGET=W/'vc-r353-six-original-timber-aux-prep/raw-originals'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def demand(ok,msg):
 if not ok:raise SystemExit('HOLD: '+msg)
def verify(path,row):
 demand(path.is_file() and not path.is_symlink() and path.stat().st_size==row['bytes'] and sha(path)==row['sha256'],'original source bytes mismatch: '+str(path))
 with Image.open(path) as im:demand(list(im.size)==[2048,2048] and im.format=='JPEG','original native pixel header mismatch: '+str(path))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['plan','copy'],nargs='?',default='plan');ap.add_argument('--minimum-free-after',type=int,default=None,help='Root-supplied fresh workspace free-byte margin required for copy');args=ap.parse_args()
 p=D/'source-receipt.json';demand(sha(p)==SEALED,'exact reviewed R351 lane receipt changed');r=json.loads(p.read_text());pair=r['optional_future_unpacked_original_2k_wood_aux'];demand(set(pair)=={'normal','arm'} and len(pair)==2,'exact paired role list held')
 total=sum(row['bytes'] for row in pair.values());demand(total==3662178,'exact total held');
 for row in pair.values():verify(Path(row['existing_original_cloud_file']),row)
 receipt={'schema':'vc-r353-optional-original-2k-timber/1','source_parent_receipt_sha256':SEALED,'source_files_verified':True,'actual_pair_bytes':total,'both_original_2048x2048':True,'binary_staging_only':args.mode=='copy','actual_import':False,'actual_PCK':False,'actual_runtime':False,'actual_raster':False,'new_explicit_raw_export_entries':{},'new_import_entries':[],'new_uid_entries':[],'copy_mode':args.mode,'source_hardlink_across_tmp_workspace_not_possible':True,'no_network_or_remote':True}
 staged_path=TARGET.parent/'raw-originals.stage-pending'
 for role,row in pair.items():
  rel=row['future_native_path'];name=Path(rel).name;demand(name in ['medieval_wood_nor_gl_2k.jpg.bin','medieval_wood_arm_2k.jpg.bin'],'unexpected destination basename');receipt['new_explicit_raw_export_entries'][rel]={'sha256':row['sha256'],'bytes':row['bytes'],'source_dimensions':[2048,2048],'adapter_input':str(TARGET.relative_to(W)/name),'license':row['license'],'provider_source_url':row['provider_source_url'],'actual_staged':False}
 if args.mode=='copy':
  demand(args.minimum_free_after is not None and args.minimum_free_after>=32*1024*1024,'explicit root storage margin >=32 MiB required');demand(not TARGET.exists() and not staged_path.exists(),'exclusive staged pair already exists; do not overwrite or repeat incomplete copy')
  free=shutil.disk_usage(W).free;demand(free>=total+args.minimum_free_after+65536,'workspace capacity guard')
  TARGET.parent.mkdir(exist_ok=True);staged_path.mkdir(mode=0o700)
  # Only the two exact authenticated future immutable bytes. No existing
  # or current material paths are overwritten. Failed partial work remains
  # quarantined and unadopted; callers must not use it as an export input.
  for row in pair.values():
   src=Path(row['existing_original_cloud_file']);dest=staged_path/Path(row['future_native_path']).name
   with src.open('rb') as f,dest.open('xb') as o:shutil.copyfileobj(f,o,1024*1024);o.flush();os.fsync(o.fileno())
   verify(dest,row);verify(src,row);os.chmod(dest,0o444)
  demand(shutil.disk_usage(W).free>=args.minimum_free_after,'post-copy floor held; pending folder not adopted')
  os.rename(staged_path,TARGET)
  for rel,entry in receipt['new_explicit_raw_export_entries'].items():
   path=TARGET/Path(rel).name;demand(path.stat().st_size==entry['bytes'] and sha(path)==entry['sha256'] and not path.stat().st_mode & stat.S_IWUSR,'final immutable staged pin mismatch');entry['actual_staged']=True
  receipt['actual_workspace_free_before']=free;receipt['actual_workspace_free_after']=shutil.disk_usage(W).free
  receipt['same_workspace_device_for_future_immutable_hardlinks']=all((TARGET/Path(rel).name).stat().st_dev==W.stat().st_dev for rel in receipt['new_explicit_raw_export_entries'])
  receipt['future_integration_note']='Both raw map files must be admitted as explicit new exact raw export entries, not .import or UID records; bind only after actual R351 pair admission. Current source, PCK and runtime unchanged.'
 print(json.dumps(receipt,indent=2,sort_keys=True))
if __name__=='__main__':main()
