"""Require full exact staged local module import closure; no runtime browser claim."""
from pathlib import Path
import re,json,hashlib,sys
S,O,runner=map(Path,sys.argv[1:]);S=S.resolve();H=lambda b:hashlib.sha256(b).hexdigest();rows={}
modules={x.name for x in S.glob('*.mjs')}
for f in sorted(modules):
 p=S/f;b=p.read_bytes();s=b.decode();deps=re.findall(r'''(?:from\s*|import\s*)["'](\./[^"']+)["']''',s)
 for d in deps:
  path=(p.parent/d).resolve();assert path.parent==S and path.name in modules,(f,d)
 rows[f]={'sha256':H(b),'local_dependencies':sorted(set(deps))}
harness=runner.read_bytes();text=harness.decode();allow=re.search(r"const moduleNames=(\[[^;]+\]);",text);assert allow
names=json.loads(allow.group(1));assert len(names)==len(set(names)) and set(names)==modules
browser_imports=re.findall(r"""import\(["']/__new/([^"']+)["']\)""",text)
assert set(browser_imports)<=modules and {'dynamic-battle-scene.mjs','bridge-client.mjs','tevy-pilot-count.mjs','current-woods-pilot-count.mjs'}<=set(browser_imports)
assert 'width:844px;height:390px' in text and 'type="importmap"' in text and 'public:false' in text
assert rows['keep-envelope-candidate.mjs']['local_dependencies']==['./opening-composition.mjs'] and 'opening-composition.mjs' in rows
O.write_text(json.dumps({'schema':'vc-r194c-local-module-closure-source-only-v1','modules':rows,'local_import_closure_exact':True,'exact_served_module_allowlist':sorted(names),'dynamic_browser_imports':sorted(set(browser_imports)),'inline_html_css_harness_sha256':H(harness),'actual_gpu':False},sort_keys=True,indent=2)+'\n')
