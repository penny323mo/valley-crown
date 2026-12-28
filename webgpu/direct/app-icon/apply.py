#!/usr/bin/env python3
"""Replace two existing web-export icons in an exact validated candidate copy."""
from pathlib import Path
from html.parser import HTMLParser
import argparse, hashlib, json
BASES = {'03b505cfc7055b7475d0757342237b27c3be1cac6da2a3c762b8700e24d0914a':862,
         '7b0555170d6ae3b12be4de5b8bd1e05f5927fb51d4a2e67147ba7e634848002c':904}
FILES = {'index.icon.png':'icon-128.png','index.apple-touch-icon.png':'icon-180.png'}
HERE = Path(__file__).resolve().parent
def record(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
class Icons(HTMLParser):
    def __init__(self):
        super().__init__(); self.links={}
    def handle_starttag(self, tag, attrs):
        if tag=='link':
            a=dict(attrs); self.links[a.get('rel')]=a.get('href')
def apply(root):
    manifest=root/'manifest.json'; package=root/'package'
    raw=manifest.read_bytes()
    base=record(raw)['sha256']
    if base not in BASES:
        raise ValueError('candidate manifest changed; review before applying')
    m=json.loads(raw)
    actual={p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file()}
    if actual!=set(m['files']) or len(actual)!=BASES[base]:
        raise ValueError('package closure mismatch')
    for name, expected in m['files'].items():
        if record((package/name).read_bytes()) != expected:
            raise ValueError('input mismatch: '+name)
    parser=Icons(); parser.feed((package/'index.html').read_text())
    if parser.links.get('apple-touch-icon')!='index.apple-touch-icon.png' or parser.links.get('icon')!='index.icon.png':
        raise ValueError('unexpected web shell icon links')
    for name, src in FILES.items():
        data=(HERE/src).read_bytes()
        temp=(package/name).with_suffix('.candidate')
        temp.write_bytes(data); temp.replace(package/name)
        m['files'][name]=record(data)
    m['payload_bytes']=sum(r['bytes'] for r in m['files'].values())
    m['source_candidate']='VC-cloud-direct-candidate-icon-v2'
    m['candidate_provenance']={'base_manifest_sha256':base,'changed_files':sorted(FILES),'no_native_change':True,'no_battlefield_render_claim':True}
    m.update(private=True,public=False,publish=False)
    temp=manifest.with_suffix('.candidate'); temp.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n'); temp.replace(manifest)
    return {'candidate_manifest_sha256':record(manifest.read_bytes())['sha256'],'changed':{name:m['files'][name] for name in FILES}}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('root',type=Path)
    print(json.dumps(apply(p.parse_args().root),indent=2))
