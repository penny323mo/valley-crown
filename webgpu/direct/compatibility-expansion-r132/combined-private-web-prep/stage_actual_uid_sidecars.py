from pathlib import Path
import json,re,hashlib,struct,os,sys,base64
O=Path(sys.argv[1]);D=Path(__file__).resolve().parent;P=O/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def row(p):return {'path':p.name,'sha256':sha(p),'bytes':p.stat().st_size}
def save(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
mat=json.loads((O/'materialization.json').read_text());assert mat['schema']=='vc-r132-private-combined-web-materialization/1' and mat['private'] and not mat['public'];assert (O/'export.exit').read_text().strip()=='0'
assert sha(O/'source-files.json')==mat['source_manifest_sha256'] and sha(O/'import-files.json')==mat['import_manifest_sha256']
source=json.loads((O/'source-files.json').read_text());imports=json.loads((O/'import-files.json').read_text())
for n,h in {**source,**imports}.items():assert sha(P/n)==h,n
new=set(str(x.relative_to(P)) for x in P.rglob('*') if x.is_file() and not str(x.relative_to(P)).startswith('.godot/'))-set(source)
# Actual one-export sidecar correction only: three namespaced shader source
# UIDs were generated with the other .gd sidecars. Admit only exact known
# shader paths from the earlier verified route-only overlay, not arbitrary
# new source, and require the same source hash and UID syntax below.
expected_shader_uids={'frontier_r122_duel_base_ground.gdshader.uid','frontier_r122_duel_district_ground.gdshader.uid','frontier_r122_duel_forecourt_ground.gdshader.uid'}
actual_shader_uids={n for n in new if n.endswith('.gdshader.uid')}
assert actual_shader_uids==expected_shader_uids,(actual_shader_uids,expected_shader_uids)
assert len(new)==32 and all((n.endswith('.gd.uid') or n in expected_shader_uids) and n[:-4] in source and sha(P/n[:-4])==source[n[:-4]] for n in new),new
for n in new:assert re.fullmatch(r'uid://[a-z0-9]+\s*',(P/n).read_text()),n
# Baseline remains immutable even after one editor export.
B=Path('/workspace/scratch/539b1a9434de/vc-r128-current-R127-combined-native-actual/project')
orig=dict(source);orig['frontier_r121_native_match_router.gd']='609ce0387f9c3da20f80c45788f89c7962b468e38bd68c616771d7d9fea4f132'
for n,h in {**orig,**imports}.items():assert sha(B/n)==h,n
log=(O/'export.log').read_text();assert not re.search(r'SCRIPT ERROR|Parse Error|Failed to export|Failed to load script',log)
stem='frontier-r132-combined-private';out=O/'output';pack=out/(stem+'.pck');wasm=out/(stem+'.wasm')
assert sha(pack)=='ccd7613297bcbc8cb05fb8282bb20d7fa7306932cb4fa5b4cf9a9228a689cfcd'
assert sha(wasm)=='26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6'
# Read actual pack directory and validate every payload's MD5 streaming.
with pack.open('rb') as f:
 h=f.read(112);assert h[:4]==b'GDPC' and struct.unpack_from('<5I',h,4)==(3,4,6,3,2)
 start,index=struct.unpack_from('<QQ',h,24);assert start==112 and start<=index<pack.stat().st_size
 f.seek(index);count,=struct.unpack('<I',f.read(4));entries={}
 for _ in range(count):
  k,=struct.unpack('<I',f.read(4));assert k>0 and k%4==0
  tag=f.read(k);n=tag.rstrip(b'\0').decode();assert n and n not in entries and not Path(n).is_absolute() and '..' not in Path(n).parts
  off,size=struct.unpack('<QQ',f.read(16));md5=f.read(16);flags,=struct.unpack('<I',f.read(4));assert flags==0 and start+off+size<=index
  entries[n]=(start+off,size,md5)
 assert f.tell()==pack.stat().st_size
 spans=sorted((o,o+z) for o,z,m in entries.values());assert all(a[1]<=b[0] for a,b in zip(spans,spans[1:]))
 for n,(o,z,m) in entries.items():
  f.seek(o);d=hashlib.md5();left=z
  while left:
   block=f.read(min(left,1024*1024));assert block;d.update(block);left-=len(block)
  assert d.digest()==m,n
 required=['frontier_r121_native_match_router','frontier_r121_native_match_selector','frontier_r51_spacing_view','frontier_r62_duel_art_view','frontier_r46_parallel_fronts_view','frontier_v45_civic_parallel_fronts_match_candidate','frontier_v45_civic_parallel_fronts_geometry_candidate','frontier_v17_civic_crossroads_timber_match','frontier_r50_timber_reserved_contacts_candidate']
 route={}
 for n in required:
  g=n+'.gdc';r=n+'.gd.remap';assert g in entries and r in entries,n
  off,z,_=entries[r];f.seek(off);assert ('res://'+g).encode() in f.read(z),r
  off,z,_=entries[g];f.seek(off);route[g]=hashlib.sha256(f.read(z)).hexdigest()
 for n in ['frontier_r51_spacing_view','frontier_r62_duel_art_view','frontier_r46_parallel_fronts_view']:
  g=n+'.tscn.remap';assert g in entries;off,z,_=entries[g];f.seek(off);remap=f.read(z).decode();path=re.search(r'path="res://([^"]+)"',remap).group(1);assert path in entries,g
 n='candidate-layout-balanced-r102.json';assert n in entries;off,z,_=entries[n];f.seek(off);assert hashlib.sha256(f.read(z)).hexdigest()==source[n]
 assert not any('proof_r127_current_quality_native_routes' in n for n in entries)
# No duplicate large data and no prior pack fallback.
stage=O/'stage';stage.mkdir();p=row(pack);p['path']=stem+'-'+p['sha256']+'.pck';os.link(pack,stage/p['path'])
w=row(wasm);os.link(wasm,stage/wasm.name)
h=out/(stem+'.html');html=h.read_text()
for suffix in ['.js','.png','.icon.png','.apple-touch-icon.png','.audio.position.worklet.js','.audio.worklet.js']:
 f=out/(stem+suffix);assert f.is_file();os.link(f,stage/f.name)
cfg=json.loads(re.search(r'const GODOT_CONFIG = (\{[^\n]+\});',html).group(1))
assert cfg['executable']==stem and cfg['fileSizes'][pack.name]==p['bytes'] and cfg['fileSizes'][wasm.name]==w['bytes'];cfg.update(mainPack=p['path'],persistentPaths=[],ensureCrossOriginIsolationHeaders=False);cfg['fileSizes'][p['path']]=cfg['fileSizes'].pop(pack.name)
m={'schema':'vc-r132-private-combined-native-stage/1','private':True,'public':False,'native_only':True,'web_admitted':[2,4,6],'stem':stem,'pack':p,'wasm':w,'native_proof_sha256':mat['native_proof_sha256'],'materialization_sha256':sha(O/'materialization.json'),'source_manifest_sha256':mat['source_manifest_sha256'],'actual_export':True,'actual_browser':False,'packed_resource_proof':route,'packed_entries':count,'generated_uid_sidecars':{n:sha(P/n) for n in sorted(new)}}
mf=stage/'r132-native-manifest.json';save(mf,m)
boot=(D/'boot.template.mjs').read_text().replace('__MANIFEST_SHA__',sha(mf)).replace('__MANIFEST_SIZE__',str(mf.stat().st_size));(stage/'boot.mjs').write_text(boot)
def sri(n):return 'sha256-'+base64.b64encode(bytes.fromhex(sha(stage/n))).decode()
a='<script src="'+stem+'.js"></script>';assert html.count(a)==1
html=html.replace(a,'<script src="'+stem+'.js" integrity="'+sri(stem+'.js')+'" crossorigin="anonymous"></script>',1)
html,n=re.subn(r'<script>\s*const GODOT_CONFIG = .*?</script>',lambda _: '<script type="application/json" id="r132-config">'+json.dumps(cfg,separators=(',',':'))+'</script>\n<script type="module" src="boot.mjs" integrity="'+sri('boot.mjs')+'" crossorigin="anonymous"></script>',html,count=1,flags=re.S);assert n==1
entry='frontier-r132-combined-private.html';(stage/entry).write_text(html)
files={x.name:row(x) for x in stage.iterdir() if x.is_file()}
save(stage/'stage-receipt.json',{'schema':'vc-r132-private-stage-receipt/1','private':True,'public':False,'actual_export':True,'actual_browser':False,'entry':entry,'manifest_sha256':sha(mf),'files':files,'native_proof_sha256':mat['native_proof_sha256'],'pack_sha256':p['sha256']})
print('Exact new private export staged; no browser yet',p['sha256'],p['bytes'],sha(stage/'stage-receipt.json'))
