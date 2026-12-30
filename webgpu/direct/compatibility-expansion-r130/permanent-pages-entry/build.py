"""Offline held source fixture; never writes a repo/live route or qualified pointer."""
from pathlib import Path
import hashlib,json,ast
p=Path(__file__).parent;d=p/'dist';(d/'play').mkdir(parents=True,exist_ok=True)
def sha(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
repo=p.parent/'vc-r114-main-source-repo'
old=repo/'webgpu/direct/r15-pages-release/stage.py'
assert sha(old)=='ba43493b51dfa55606a169bd297f63e90b0280b8a6b86bec937eb626011dfbb1'
# Extract historical existing manifest literal rather than invent a new PWA identity.
tree=ast.parse(old.read_text());manifest=None
for n in ast.walk(tree):
 if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='write' and len(n.args)==2:
  if isinstance(n.args[0],ast.BinOp) and isinstance(n.args[0].right,ast.Constant) and n.args[0].right.value=='manifest.webmanifest':
   manifest=ast.literal_eval(n.args[1].left.args[0])
assert manifest and manifest['id']==manifest['scope']==manifest['start_url']=='./' and manifest['display']=='standalone'
src=(p/'gate.mjs').read_text()+'\n'+(p/'runtime.js.part').read_text();assert '</script' not in src.lower()
html=(p/'index.template.html').read_text().replace('__INLINE_GATE__',src)
for n in ('index.html','play/index.html','builds/vc-e34dd7caadc3/index.html'):
 f=d/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(html)
(d/'manifest.webmanifest').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
(d/'latest.json').write_text(json.dumps({'schema':'vc-latest-pointer/2','state':'hold','last_known_public_release':'r15','candidate':'r130','reason':'Offline held source fixture. No actual public release admitted.'},separators=(',',':'))+'\n')
