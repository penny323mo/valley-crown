from pathlib import Path
import hashlib,json,zipfile,sys,shutil
D=Path(__file__).resolve().parent;R,base,stablezip,paidzip,corezip,roles,out=map(Path,sys.argv[1:])
H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes())
cfg=J(D/'pair-config.json');assert cfg['private'] and not cfg['public'] and cfg['actual_stable_independently_qualified'] and not cfg['native_game_stream']
assert H((D/'pair-config.json').read_bytes())=='ae22d0d8789a066b027e514673e82a9fb107124fd78737dc0297bc85ca57eddb'
assert H((base/'runtime/dynamic-battle-scene.mjs').read_bytes())=='61d829ce720b8eb48049fefdb059f07dcfb5f0b838dd3ea8391180c9f5a4f2f7'
assert H((base/'assets/assembled-catalog.json').read_bytes())==cfg['original_catalog']['sha256']
for p,n,h in [(stablezip,3437066,'92b2cd54a953298754bc396708d38d8f0aedaebcd4846b4700d0cc36a1fc2bbb'),(paidzip,None,'19fcb838bf699f22559dd8687b392a0698aa71f6d3429dfc0607be2404f10b00'),(corezip,106100,'825d1cb14c9f81c606c19e5d9a8d90532d89608c7798acbfdce10f2024a5770f')]:
 b=p.read_bytes();assert (n is None or n==len(b)) and H(b)==h;assert zipfile.ZipFile(p).testzip() is None
out.mkdir(parents=True,exist_ok=False)
def write(k,b):
 pin=cfg['files'][k];assert len(b)==pin['bytes'] and H(b)==pin['sha256'],k
 p=out/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
with zipfile.ZipFile(stablezip)as z:
 stable='results/actual-4/stable-current-site8.glb';write('assets/stable-current/stable-current-site8.glb',z.read(stable));s=json.loads(z.read('results/actual-4/stable-current-site8-source.json'));assert s['actual_materials_fully_ported'] and not s['actual_unported_shader_rows'] and not s['actual_unported_triplanar_rows'] and s['actual_site_row']==cfg['stable']['source_site_row'];assert json.loads(z.read('results/actual-4/actual-strict-cleanup-log.json'))['strict_no_cleanup_or_script_errors']
with zipfile.ZipFile(paidzip)as z:
 for k in ['idle','moving','arrived']:
  b=z.read('results/actual-4/horse-'+k+'.json');a=json.loads(b);assert next(x for x in a['sites']if x['id']==8)==cfg['stable']['source_site_row'];write('frozen/'+k+'.json',b)
with zipfile.ZipFile(corezip)as z:
 n=[x for x in z.namelist()if Path(x).name=='original-horse-team0.glb'];assert len(n)==1;write('candidate-assets/original-core.glb',z.read(n[0]))
write('candidate-assets/rider0.glb',(roles/'armour-team0.glb').read_bytes());write('candidate-assets/rider1.glb',(roles/'armour-team1.glb').read_bytes())
for k in cfg['files']:
 if (out/k).exists():continue
 assert k.startswith('candidate-assets/') and (D/k).is_file(),k
 write(k,(D/k).read_bytes())
assert len(list(p for p in out.rglob('*')if p.is_file()))==len(cfg['files'])
(out/'pair-config.json').write_bytes((D/'pair-config.json').read_bytes())
print('ACTUAL exact complete frozen comparison source closure',len(cfg['files']),H((out/'pair-config.json').read_bytes()))
