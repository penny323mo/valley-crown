#!/usr/bin/env python3
"""Generate distinct loopback-only R179 transport stage from exact official export.
No Godot, browser, upload, hosting, artifact mutation or retry.
Run: python prepare_private_pack_adoption.py OFFICIAL_EXPORT_DIR PIN_JSON NEW_STAGE_DIR
Pins: original export receipt with exact files/output_files map.
"""
import argparse,base64,hashlib,json,os,re
from pathlib import Path
from r179_engine_patch import patch_js
BASE='e3f56ee40e6f84371053db06692cfac15e2c8659547b11c6b2dfa1996dabd981'
OVERLAY='d80a790382fc2318058decd3c04413a2b310f430c28fdff3a5d5ffdd70159de3'
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def row(p):return {'bytes':p.stat().st_size,'sha256':digest(p)}
def sri(b):return 'sha256-'+base64.b64encode(hashlib.sha256(b).digest()).decode()
def exact(s,old,new):
 if s.count(old)!=1:raise ValueError('nonunique official shell anchor')
 return s.replace(old,new,1)
ap=argparse.ArgumentParser();ap.add_argument('official',type=Path);ap.add_argument('pins',type=Path);ap.add_argument('new_stage',type=Path);ap.add_argument('--custom-template',type=Path,default=Path(__file__).parent/'private_loader.html');modes=ap.add_mutually_exclusive_group();modes.add_argument('--private-six',action='store_true',help='Admit existing private R218 six-player Web route only');modes.add_argument('--private-r102-six',action='store_true',help='Admit exact private R402 R102 fresh-only six-player Web route');a=ap.parse_args()
src=a.official.resolve();dest=a.new_stage.resolve();assert src!=dest and src not in dest.parents and not dest.exists()
r=json.loads(a.pins.read_text());pins=r.get('output_files') or r.get('files')
actual={p.name:row(p) for p in src.iterdir() if p.is_file()}
assert actual==pins and len(actual)==9, 'exact nine original export artifacts required'
htmls=list(src.glob('*.html'));assert len(htmls)==1
html=htmls[0];stem=html.stem;assert re.fullmatch(r'[A-Za-z0-9._-]+',stem)
pck=stem+'.pck';wasm=stem+'.wasm';js=stem+'.js'
assert actual[js]['sha256']==BASE
orig=html.read_text()
m=re.search(r'^const GODOT_CONFIG = (\{[^\n]*\});\s*^const GODOT_THREADS_ENABLED = false;',orig,re.M)
assert m and orig.count('engine.startGame({')==1
custom='id="loading"' in orig
if custom:
 template=a.custom_template.read_text()
 assert digest(a.custom_template)=='23a23317deb3a1be19b84f84d0b40c5ff711f2ba9cf73a010d1727dc54a4359f', 'exact canonical custom template required'
 tpl=template.replace('$GODOT_CONFIG',m.group(1)).replace('$GODOT_THREADS_ENABLED','false').replace('$GODOT_URL',js)
 assert tpl.count('$GODOT_HEAD_INCLUDE')==1
 left,right=tpl.split('$GODOT_HEAD_INCLUDE')
 assert orig.startswith(left) and (orig.endswith(right) or orig.endswith(right+'\n')), 'custom generated shell does not exactly reproduce canonical template (allow official exporter final newline only)'
 assert all(orig.count('id="'+i+'"')==1 for i in ('loading','progress','phase','count','detail','failure','retry','canvas'))
else:
 assert all(orig.count('id="'+i+'"')==1 for i in ('status','status-progress','status-notice','canvas'))
cfg=json.loads(m.group(1))
assert cfg['executable']==stem and cfg['args']==[] and cfg['gdextensionLibs']==[] and cfg['experimentalVK'] is False and not cfg.get('serviceWorker')
assert cfg['fileSizes']=={pck:actual[pck]['bytes'],wasm:actual[wasm]['bytes']}
# Exact original generated JS re-patched from the archived source recipe.
newjs=patch_js((src/js).read_text()).encode();assert hashlib.sha256(newjs).hexdigest()==OVERLAY
q={'stem':stem,'pack':{'path':pck,**actual[pck]},'wasm':{'path':wasm,**actual[wasm]},'official_engine_sha256':BASE,'private_engine_sha256':OVERLAY}
boot=(Path(__file__).parent/'private_pack_boot.js').read_text()
boot=exact(boot,'__EXACT_PRIVATE_PINS__',json.dumps(q,separators=(',',':')))
private_args=['--vc-four-startup-memory-probe']+(['--r272-private-six-balanced-web'] if a.private_six else (['--r402-private-six-r102-web'] if a.private_r102_six else []))
boot=exact(boot,'__EXACT_OFFICIAL_CONFIG__',json.dumps(cfg,separators=(',',':')))
boot=exact(boot,'__EXACT_PRIVATE_USER_ARGS__',json.dumps(private_args,separators=(',',':'))).encode()
assert len(re.findall(r'<script>\s*(?:"use strict";\s*)?const GODOT_CONFIG = .*?</script>',orig,re.S))==1
newhtml=re.sub(r'<script>\s*(?:"use strict";\s*)?const GODOT_CONFIG = .*?</script>','<script src="private-pack-boot.js" integrity="'+sri(boot)+'"></script>',orig,flags=re.S,count=1)
newhtml=exact(newhtml,'<script src="'+js+'"></script>','<script src="'+js+'" integrity="'+sri(newjs)+'"></script>')
newhtml=exact(newhtml,'<head>',"""<head>\n<meta http-equiv="Content-Security-Policy" content="connect-src 'self'">""")
dest.mkdir(parents=True,exist_ok=False)
# Distinct small files; unchanged pack/WASM and assets only referenced via
# stage symlinks. Never mutate symlinks or original source directory.
for k in actual:
 if k in (html.name,js):continue
 (dest/k).symlink_to(src/k)
 if row(dest/k)!=actual[k]:raise RuntimeError('exact asset link mismatch')
(dest/js).write_bytes(newjs);(dest/'private-pack-boot.js').write_bytes(boot);(dest/'private-adoption.html').write_text(newhtml)
assert all(row(src/k)==v for k,v in actual.items())
assert not os.path.samefile(src/js,dest/js)
assert row(dest/pck)==actual[pck] and row(dest/wasm)==actual[wasm]
files={p.name:row(p) for p in dest.iterdir() if p.is_file()}
out=dest.parent/(dest.name+'-receipt.json')
assert not out.exists()
receipt={'status':'SOURCE_PREPARATION_PASS_NO_BROWSER','entry':'private-adoption.html','source_official_artifacts':actual,'files':files,'mode':'r179-exclusive-adoption-private-loopback-only','source_default_native_args_unchanged':True,'private_diagnostic_user_args':private_args,'actual_shell_kind':'canonical-custom' if custom else 'official-default','source_config':cfg,'source_original_unchanged':True,'actual_browser':False,'actual_pack_alias_verified_in_runtime':False,'actual_rss_or_cause_proven':False,'public':False}
out.write_text(json.dumps(receipt,indent=2)+'\n');print(out)
