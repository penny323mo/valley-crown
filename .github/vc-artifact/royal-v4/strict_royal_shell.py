"""Future final official pack/site shell proof. No actual export or publication.
Keep all 12 historical shell config modes; add one noargs Product alias only.
"""
import hashlib,json,re,stat,zipfile,sys
from pathlib import Path
import strict_royal_pack as gate
from royal_donor_proof import load_exact_donor,row,H
gate.load_config(); S=gate.S; P=gate.P
D=Path(__file__).resolve().parent
# Exact runtime shell/tool pins from prior actual, not new guessed engine.
OLD=D/'runtime-pins.json'
N=json.loads(OLD.read_bytes())
pattern=re.compile(r'const GODOT_CONFIG = (\{[^\n]*\});')
def config(raw):
 s=raw.decode();m=pattern.findall(s);assert len(m)==1
 return s,json.loads(m[0])
def planned_configs(files,p,new_pack_bytes):
 size={'index.pck':new_pack_bytes,'index.wasm':len(files['index.wasm'])};shells={};new={}
 for k in p['shells']:
  old=files[k];text,oc=config(old);assert oc['persistentPaths']==[] and oc['args']==p['shells'][k]['args']
  nc=oc|{'fileSizes':size}
  result=pattern.sub('const GODOT_CONFIG = '+json.dumps(nc,separators=(',',':'))+';',text)
  assert config(result.encode())[1]==nc and pattern.sub('const GODOT_CONFIG = '+json.dumps(oc,separators=(',',':'))+';',result)==text
  new[k]=result.encode();shells[k]={'args':oc['args'],'persistentPaths':[],'fileSizes':size}
 assert len(new)==13 and shells['index-v5.html']['args']==[] and shells['index.html']['args']==['--','--compact-v9-satellite-ui']
 assert new['index-regional-product.html']==new['index-v5.html'] and shells['index-regional-product.html']['args']==[] and shells['index-regional-product.html']['persistentPaths']==[]
 new['index-regional-royal.html']=new['index-v5.html'];shells['index-regional-royal.html']=shells['index-v5.html'].copy()
 assert len(new)==14 and shells['index-regional-royal.html']['args']==[]
 return new,shells
def final_site(official,donor,pack_audit,out):
 a=json.loads(pack_audit.read_bytes());p,files,oldraw,base,t,e,scene=load_exact_donor(donor);raw=(official/'index.pck').read_bytes()
 assert row(raw)==a['pack'] and a['entry_count']==1322 and a['old_uid_exact_plus27'] and a['changed_and_added_first_second_raw_exact'] and not a['publish']
 names=set(x.name for x in official.iterdir() if x.is_file());assert names==set(N['official_runtime_names'])
 for k in names-{'index.html','index.pck'}:assert (official/k).read_bytes()==files[k],k
 txt,cfg=config((official/'index.html').read_bytes())
 assert H(pattern.sub('const GODOT_CONFIG = CONFIG;',txt).encode())==N['official_shell_normalized_sha256']
 assert cfg==N['official_shell_config']|{'fileSizes':{'index.pck':len(raw),'index.wasm':len(files['index.wasm'])}}
 shells,configs=planned_configs(files,p,len(raw));assert not out.exists();out.mkdir();site=out/'site';site.mkdir()
 new_credit=gate.parse(raw)[-1]['ui/fonts/ROYAL-FONT-CREDITS.md'];assert row(new_credit)==S['ui/fonts/ROYAL-FONT-CREDITS.md']
 all_files=files|shells|{'index.pck':raw,'licenses/ui/fonts/ROYAL-FONT-CREDITS.md':new_credit};assert len(all_files)==60
 for k,b in all_files.items():
  if k.startswith('licenses/'):assert row(b)==S[k.removeprefix('licenses/')]
  dest=site/k;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
 rows={k:row((site/k).read_bytes()) for k in all_files}
 assert all(rows[k]==p['files'][k] for k in files if k!='index.pck' and k not in p['shells'])
 z=out/'reference.zip'
 with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zz:
  for k in sorted(rows):
   zi=zipfile.ZipInfo(k,date_time=(2026,12,25,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o644)<<16
   zz.writestr(zi,(site/k).read_bytes(),compresslevel=6)
 with zipfile.ZipFile(z) as zz:assert zz.testzip() is None and {k:row(zz.read(k)) for k in zz.namelist()}==rows
 result=a|{'source_manifest_sha256':P['source_manifest_sha256'],'source_count':1325,'source_commit':P['source_commit'],'source_tree':P['source_tree'],'royal_headless_proof_sha256':P['royal_headless_proof_sha256'],'royal_native_market_sha256':P['royal_native_market_sha256'],'royal_native_forest_sha256':P['royal_native_forest_sha256'],'files':rows,'archive':row(z.read_bytes()),'shells':{k:configs[k]|{'same_pck_sha256':H(raw),'sha256':H(shells[k])} for k in configs},'old_shell_configs_preserved':True,'ordinary_primary_new_shell':'index-regional-royal.html','ordinary_primary_args':[],'release_ready':False,'publish':False}
 (out/'reference-audit.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 if sys.argv[1]=='donor-shell-dry':
  p,files,*_=load_exact_donor(Path(sys.argv[2]));shells,configs=planned_configs(files,p,p['pack']['bytes'])
  assert all(shells[k]==files[k] for k in p['shells']) and shells['index-regional-product.html']==files['index-v5.html'] and shells['index-regional-royal.html']==files['index-v5.html']
  print('Actual donor 13 old shell reconstruction byte-exact with unchanged size; retained ordinary noargs alias equals prior index-v5 actual. Future pack not created.')
 elif sys.argv[1]=='final-site':final_site(*map(Path,sys.argv[2:]))
 else:raise SystemExit(2)
