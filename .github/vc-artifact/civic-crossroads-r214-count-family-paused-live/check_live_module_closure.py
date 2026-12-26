from pathlib import Path
import re,json,hashlib,sys
D,O,run=map(Path,sys.argv[1:]);D=D.resolve();H=lambda b:hashlib.sha256(b).hexdigest();s=run.read_text();m=re.search(r'const sourceList=(\[[^;]+\]);',s);assert m;names=json.loads(m.group(1));assert len(names)==len(set(names)) and 'battle-console.css' in names;modules={x.name for x in D.glob('*.mjs')};assert set(names)==modules|{'battle-console.css'}
rows={}
for f in sorted(modules):
 p=D/f;b=p.read_bytes();deps=re.findall(r'''(?:from\s*|import\s*)["'](\./[^"']+)["']''',b.decode());assert all((p.parent/x).resolve().parent==D and (p.parent/x).name in modules for x in deps);rows[f]={'sha256':H(b),'local_dependencies':sorted(set(deps))}
imports=re.findall(r'''import\(["']/__new/([^"']+)["']\)''',s);assert set(imports)<=modules and 'hosted-integrate-count.mjs' in imports and 'r190-current-map-art' in s
assert 'index-regional-royal.html' in s and 'artDelta:true' in s and '568x320' in s and '844x390' in s
O.write_text(json.dumps({'schema':'vc-r203-live-count-source-closure-v1','modules':rows,'module_allowlist':names,'dynamic_browser_imports':imports,'actual_css_sha256':H((D/'battle-console.css').read_bytes()),'harness_sha256':H(run.read_bytes()),'explicit_native_profile':'r190-current-map-art','actual_live_browser_verified':False},sort_keys=True,indent=2)+'\n')
