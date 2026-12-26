from pathlib import Path
import hashlib,json,sys,shutil
# Exact one-source overlay, not a public release or generalized paid admission.
mode,base,manifest,module,out=sys.argv[1:];base,manifest,module,out=map(Path,(base,manifest,module,out))
H=lambda b:hashlib.sha256(b).hexdigest();row=lambda b:{'bytes':len(b),'sha256':H(b)}
spec={
 '838-count':{'manifest':'f136c14d9ffba5740f273501f5437d7293aeb412fba0a2c99a13976b0698c38c','count':838,'path':'runtime/battle-console-count-v2.mjs','prior':'e3088166f43dac13776773f54d89e644e35cdc293b2cb82359edaa069a791c8f','candidate':'74cddb8ca46d6ab1d0e33f859656d80929e4a6196a4e0189d71ea2f6b6dbc4ce','prior_bytes':28096,'candidate_bytes':28182,'pck':'0185bfba02523538ef8a26d7c682bffba5dc43b62755b6456221e5b257994294','actual_same_source_6p568_proof':True,'actual_this_integrated_static_pending':True},
 '829-four-port':{'manifest':'a732bde5ec3c565d38181db9acb3a5424ed57c15cc57f42f72b3b7687ea9672d','count':829,'path':'runtime/battle-console-portraits.mjs','prior':'02e200f66c9657adf6f680249c62261a68e611bacd48f3e0a49b04a3bd34d081','candidate':'8b1494357a6acb3040da1864078e30f48d5445ec15241959d4c80934ccd48756','prior_bytes':25412,'candidate_bytes':25742,'pck':'391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0','actual_same_source_6p568_proof':False,'actual_this_integrated_static_pending':True}
}[mode]
raw=manifest.read_bytes();a=json.loads(raw);b=module.read_bytes();k=spec['path'];assert H(raw)==spec['manifest'] and a['public'] is False and a['publish'] is False and a['file_count']==len(a['files'])==spec['count'] and a['files']['index.pck']['sha256']==spec['pck']
assert a['files'][k]=={'bytes':spec['prior_bytes'],'sha256':spec['prior']} and row(b)=={'bytes':spec['candidate_bytes'],'sha256':spec['candidate']}
f=dict(a['files']);f[k]=row(b);m=dict(a);m.update({'schema':'vc-private-exact-costless-category-one-source-overlay/1','prior_exact_manifest':row(raw),'actual_category_scope':'build/train/economy method set_deck_category null display_cost only; all current native/displayed endpoints coherent','actual_6p568_prior_exact_module_live_artifact':{'run':52013059479,'job':160819696593,'artifact':17937648322,'bytes':4457986,'sha256':'070a746f11d97e9ffc2793560ca8cad50fff4b821f8ecc48bfdadb45fb3e7831','receipt_sha256':'6b868cd52ad99aa83e6d31a28ff262aa926f2f328c0c87e587da2eb802145bda','module_sha256':'74cddb8ca46d6ab1d0e33f859656d80929e4a6196a4e0189d71ea2f6b6dbc4ce'},'actual_category_same_module_actual_6p568_qualified':spec['actual_same_source_6p568_proof'],'actual_category_four_port_source_only_pending':mode=='829-four-port','actual_integrated_category_browser_pending':True,'actual_single_category_changed':{k:{'before':a['files'][k],'after':row(b)}},'actual_no_native_or_paid_guard_change':True,'files':f,'payload_bytes':sum(x['bytes']for x in f.values())})
assert set(f)==set(a['files']) and [n for n in f if f[n]!=a['files'][n]]==[k]
raw_result=(json.dumps(m,sort_keys=True,indent=2)+'\n').encode()
if str(out)!='--dry-run':
 assert not out.exists() and {p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file()}==set(a['files'])
 for n,v in a['files'].items():
  p=base/n;assert row(p.read_bytes())==v,n
 out.mkdir(parents=True)
 for n,v in f.items():
  p=out/'package'/n;p.parent.mkdir(parents=True,exist_ok=True)
  if n==k:p.write_bytes(b)
  else:shutil.copyfile(base/n,p)
  assert row(p.read_bytes())==v,n
 assert {p.relative_to(out/'package').as_posix()for p in (out/'package').rglob('*')if p.is_file()}==set(f)
 (out/'manifest.json').write_bytes(raw_result)
print(json.dumps({'mode':mode,'file_count':len(f),'payload_bytes':m['payload_bytes'],'manifest_sha256':H(raw_result),'manifest_bytes':len(raw_result),'one_change':k,'module_sha256':H(b),'actual_integrated_pending':True},sort_keys=True))
