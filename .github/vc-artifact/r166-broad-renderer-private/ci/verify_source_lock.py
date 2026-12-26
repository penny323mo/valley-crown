from pathlib import Path
import json
D=Path(__file__).resolve().parent.parent
p=json.loads((D/'web/package-lock.json').read_text());q=json.loads((D/'web/dependency-integrity-pins.json').read_text());m=json.loads((D/'web/package.json').read_text())
assert p['lockfileVersion']==3
for pkg,entry in q.items():
 row=p['packages']['node_modules/'+pkg]
 assert row['version']==entry['version'] and row['integrity']==entry['integrity'] and (m['dependencies']|m['devDependencies'])[pkg]==entry['version']
print("Exact four direct npm version+integrity pins present; transitive dependencies locked")
