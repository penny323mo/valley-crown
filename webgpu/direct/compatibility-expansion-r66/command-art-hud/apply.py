#!/usr/bin/env python3
"""Apply scoped native presentation module to an independently chosen exact checkout."""
import hashlib,os,sys,tempfile
from pathlib import Path
PARENT='3723c14bb6423e8b6d372ef840f8cbeddbacd7ba0347e15a71e22b3c74789ea3'
RESULT='97e978e52e30360456791d9bb1d77091008b278276b25146ad71e6c2cc9c19de'
source=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def update(root):
 root=Path(root).resolve();p=root/'frontier_team_view.gd';module=root/'frontier_r66_command_art_hud.gd'
 original=p.read_bytes()
 assert sha(original)==PARENT and not p.is_symlink() and not module.exists(),'HOLD wrong parent or module exists'
 payload=(source/'frontier_r66_command_art_hud.gd').read_bytes()
 expected=(source/'SHA256SUMS').read_text().splitlines()[0].split()[0];assert sha(payload)==expected
 hook=b'\trefresh_result()\n\nfunc sync_realm_card_hint():'
 var=b'var command_prices:Dictionary={}'
 assert original.count(hook)==original.count(var)==1
 changed=original.replace(hook,b'\trefresh_result()\n\tR66CommandArtHUD.refresh(self)\n\nfunc sync_realm_card_hint():').replace(var,b'const R66CommandArtHUD=preload("res://frontier_r66_command_art_hud.gd")\n'+var)
 assert sha(changed)==RESULT
 # Replacement instead of writes through hardlinks; only selected candidate touched.
 def write(path,data):
  with tempfile.NamedTemporaryFile(dir=root,delete=False) as f:f.write(data);tmp=f.name
  os.chmod(tmp,0o644);os.replace(tmp,path)
 write(module,payload);write(p,changed)
 print('Scoped source applied; no export/browser/deploy. '+RESULT)
if __name__=='__main__':
 if len(sys.argv)!=2:raise SystemExit('Usage: python apply.py PROJECT_SOURCE_DIR')
 update(sys.argv[1])
