"""Single actual native state-machine proof against independent exact post-export source."""
from pathlib import Path
import os,shutil,subprocess,json,hashlib,re
from export_once_cross_volume import rows,manifest,sha,ENGINE,need
BASE=Path('/workspace/scratch/539b1a9434de/vc-r65-native-lease-export')
DEST=BASE.parent/'vc-r65-native-lease-post-proof'
assert not DEST.exists() and sha(BASE/'export-receipt.json')=='50f7f2235aaa98770086816c9569a80bd03c93368924978e867f4f588586675b'
rec=json.loads((BASE/'export-receipt.json').read_text());SRC=BASE/'project'
before=rows(SRC);imports=rows(SRC,True);full=rows(SRC,all_files=True)
assert manifest(before)==rec['source'] and manifest(imports)==rec['imports']
DEST.mkdir();dst=DEST/'project';shutil.copytree(SRC,dst,copy_function=shutil.copy2)
assert rows(dst,all_files=True)==full
for name in ['config','data','cache']:(DEST/name).mkdir()
env=dict(os.environ,XDG_CONFIG_HOME=str(DEST/'config'),XDG_DATA_HOME=str(DEST/'data'),XDG_CACHE_HOME=str(DEST/'cache'))
log=DEST/'native.log'
with log.open('x') as fh:
 p=subprocess.run([str(ENGINE),'--headless','--path',str(dst),'-s','res://proof_r62_native_lease.gd'],stdout=fh,stderr=subprocess.STDOUT,env=env,timeout=240)
t=log.read_text();print(t[-12000:])
assert p.returncode==0 and not re.search(r'(?im)^(SCRIPT ERROR|ERROR):|ObjectDB instances leaked|resources still in use',t)
print('SOURCE_BEFORE',manifest(before),'IMPORTS_BEFORE',manifest(imports))
assert rows(SRC,all_files=True)==full and rows(dst)==before and rows(dst,True)==imports
lines=[line for line in t.splitlines() if line.startswith('R62_NATIVE_LEASE_')]
print('PROOF_LINES',lines)
out={'schema':'vc-r65-actual-post-export-native-state/1','actual_native_run':True,'synthetic_host_attestation_for_native_state_only':True,'actual_gpu':False,'actual_browser_overlay':False,'actual_pixels':False,'pack_sha256':rec['pack_sha256'],'export_receipt_sha256':sha(BASE/'export-receipt.json'),'source':manifest(before),'imports':manifest(imports),'source_unchanged':True,'exit':p.returncode,'native_log_sha256':sha(log),'native_log_bytes':log.stat().st_size,'result_line':lines}
# Actual pass marker uses exact fixture string; parse separate JSON below.
marker='R62_NATIVE_LEASE_STATE_MACHINE '
match=[line for line in t.splitlines() if line.startswith(marker)]
assert len(match)==1,('unexpected marker',match,lines)
actual=json.loads(match[0][len(marker):]);assert actual['pass'] and actual['active_actual_viewport_disable_3d'] and not actual['expired_actual_viewport_disable_3d'] and not actual['paused_actual_viewport_disable_3d'] and actual['expired_tick']>actual['active_tick']
out['actual']=actual;out['pass']=True
(DEST/'post-export-native-state-proof.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print('RECEIPT',sha(DEST/'post-export-native-state-proof.json'))
