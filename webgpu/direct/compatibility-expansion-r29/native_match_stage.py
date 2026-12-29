import pathlib as P,hashlib,json,zlib,base64,re,shutil
import argparse
a=argparse.ArgumentParser();a.add_argument('repo',type=P.Path);a.add_argument('output',type=P.Path);a=a.parse_args();r=a.repo.resolve()/'rebuild'; p=r.parent/'.github/vc-artifact/civic-crossroads-r274b-count-safe-private-official'; pins=json.loads((p/'pins.json').read_text()); b=zlib.decompress(base64.b85decode(b''.join((p/f'source.part-{i:02d}').read_bytes() for i in range(pins['source_parts'])))); assert hashlib.sha256(b).hexdigest()==pins['source_manifest_sha256']; s=json.loads(b); dest=a.output.resolve(); dest.mkdir(parents=True,exist_ok=True); todo=['frontier_v17_civic_crossroads_timber_match.gd','frontier_v19_civic_crossroads_timber_secure_composition_ai.gd']; rows={}; bad=[]
while todo:
 k=todo.pop();
 if k in rows:continue
 if k not in s: bad.append((k,'no manifest'));continue
 for path in (p/k,r/k):
  if path.is_file():
   d=path.read_bytes(); h=hashlib.sha256(d).hexdigest()
   if h==s[k]['sha256'] and len(d)==s[k]['bytes']:break
 else:bad.append((k,'no exact source'));continue
 rows[k]=dict(s[k],origin=str(path.relative_to(r.parent))); target=dest/k;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(d);todo.extend(re.findall(r'res://([^"\']+\.gd)["\']',d.decode()))
print('closure',len(rows),'missing',bad); assert not bad
(dest/'closure.json').write_text(json.dumps({'manifest':pins['source_manifest_sha256'],'closure':rows},indent=2)); (dest/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Native proof R29"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
