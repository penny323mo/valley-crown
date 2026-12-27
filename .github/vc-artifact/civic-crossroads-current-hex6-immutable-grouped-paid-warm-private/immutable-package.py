"""Exact private package archive, source only; no admission or deployment implied."""
import argparse, hashlib, json, os, stat, zipfile
from pathlib import Path, PurePosixPath
H=lambda b:hashlib.sha256(b).hexdigest()
def load_manifest(b, expected):
    assert H(b)==expected, 'manifest hash mismatch'
    m=json.loads(b); f=m['files']
    assert isinstance(f,dict) and len(f)==m['file_count']
    assert sum(x['bytes'] for x in f.values())==m['payload_bytes']
    assert len(set(x.casefold() for x in f))==len(f)
    for x,r in f.items():
        p=PurePosixPath(x)
        assert x==p.as_posix() and not p.is_absolute() and '..' not in p.parts and '\\' not in x and ':' not in x
        assert isinstance(r['bytes'],int) and r['bytes']>=0 and len(r['sha256'])==64
    assert m.get('private') is True and m.get('public') is False and m.get('publish') is False
    return m
def verified(b,r):
    assert len(b)==r['bytes'] and H(b)==r['sha256']
def check(z,expected):
    with zipfile.ZipFile(z) as a:
        b=a.read('manifest.json'); m=load_manifest(b,expected)
        names=a.namelist()
        assert names==['manifest.json']+['package/'+x for x in sorted(m['files'])] and len(names)==len(set(names))
        assert a.testzip() is None
        for x,r in m['files'].items(): verified(a.read('package/'+x),r)
    return m
def zi(name):
    i=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|0o644)<<16; i.compress_type=zipfile.ZIP_STORED; return i
def main():
    p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('manifest',type=Path);p.add_argument('expected');p.add_argument('out',type=Path);p.add_argument('--provenance',type=Path);a=p.parse_args()
    b=a.manifest.read_bytes();m=load_manifest(b,a.expected)
    assert set(x.relative_to(a.package).as_posix() for x in a.package.rglob('*') if x.is_file())==set(m['files'])
    assert not any(x.is_symlink() for x in a.package.rglob('*'))
    a.out.mkdir(parents=True,exist_ok=False);z=a.out/'package.zip'
    with zipfile.ZipFile(z,'x',allowZip64=True) as f:
        f.writestr(zi('manifest.json'),b)
        for x,r in sorted(m['files'].items()):
            data=(a.package/x).read_bytes();verified(data,r);f.writestr(zi('package/'+x),data)
    assert check(z,a.expected)==m
    provenance=json.loads(a.provenance.read_bytes()) if a.provenance else {}
    receipt={'schema':'vc-immutable-private-source-package/1','private':True,'public':False,'publish':False,'manifest_sha256':a.expected,'archive_bytes':z.stat().st_size,'archive_sha256':H(z.read_bytes()),'files':m['file_count'],'payload_bytes':m['payload_bytes'],'pck':m['pck'],'actual_ci_source_package':os.environ.get('GITHUB_ACTIONS')=='true','ci':{k:os.environ.get(k) for k in ('GITHUB_SHA','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_REPOSITORY','RUNNER_OS')},'roundtrip_all_paths_crc_sha256':True,'qualification_scope':provenance}
    (a.out/'package-receipt.json').write_bytes((json.dumps(receipt,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(receipt,sort_keys=True))
if __name__=='__main__':main()
