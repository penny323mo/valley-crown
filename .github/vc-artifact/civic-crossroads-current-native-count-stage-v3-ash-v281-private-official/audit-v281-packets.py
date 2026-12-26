from pathlib import Path
import hashlib,json,base64,re,sys
ROOT=Path('recovery-stock43-focused-native-repro-SOURCE')
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)}
def audit(wire,counts,check_local_hashes=False):
 p=Path(wire);rb=(p/'receipt.json').read_bytes();r=json.loads(rb);assert r['checks']==120 and r['failures']==[] and r['arm']=='4' and r['lineage']==3 and r['native_only'] and not r['public'] and not r['webgpu_rendered']
 assert (p/'actual.exit').read_text().strip()=='0' and not re.search(r'(^|\s)(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)',(p/'actual.log').read_text(),re.M)
 x=r['result'];assert x['actual_outpost_all_role_current_authority'] and x['actual_tick181_neutral_outpost_native_hidden'] and all(a['accepted'] is True for a in x['actual_route'])
 assert [q['target'] for q in x['actual_route']]==[[49,4],[43,-2],[35,0],[27,0],[19,0]]
 ss=x['actual_stock43_samples'];assert [q['tick']for q in ss]==list(range(175,187))
 assert all(q['actual_bridge_default_off_on_off_exact'] and q['native_model_and_view_current_equal'] and not q['wire_full_authority'] for q in ss)
 rows=[]
 for tick in (175,181,183,186):
  b=(p/f'actual-r281-wire-tick{tick}-on.json').read_bytes();f=json.loads(b);assert f['tick']==tick and f['lineage']==3
  terrain=f['terrain'];mask=base64.b64decode(terrain['current_b64'],validate=True);assert terrain['radius']==128 and terrain['width']==257 and len(mask)==257**2 and set(mask)<={0,255}
  o=f['outpost_stock_presentation'];assert o['schema']=='vc-r281-current-outpost-stock-presentation/1' and o['valid'] and o['eligible'] and not o['public'];a=o['rows'];assert len({q['id']for q in a})==len(a)
  by={q['id']:q for q in a};assert by=={q['id']:q for q in ss[tick-175]['full_outpost_authority_candidate']['rows']}
  for q in a:
   cc=q['actual_current_support_cells'];assert len(set(map(tuple,cc)))==len(cc) and q['actual_support_cell_count']==(0 if q['state']=='native_neutral_hidden' else (5 if q['kind']==1 else 8))
   assert all(-128<=c[0]<=128 and -128<=c[1]<=128 and mask[(c[1]+128)*257+c[0]+128]==255 for c in cc)
   if q['state']=='native_neutral_hidden':assert q['owner']==-1 and not cc and not q['native_marker_visible'] and not q['actual_support_full_current']
   elif q['state']=='native_owned_current_partial':assert q['owner']>=0 and 0<len(cc)<q['actual_support_cell_count'] and q['native_marker_visible'] and not q['actual_support_full_current']
   else:assert q['state']=='native_owned_current_full' and q['owner']>=0 and len(cc)==q['actual_support_cell_count'] and q['native_marker_visible'] and q['actual_support_full_current']
  if tick==175:assert set(by)=={46,47,48}
  elif tick==181:assert all(by[k]['state']=='native_neutral_hidden' for k in (40,43,44))
  else:assert all(by[k]['state']=='native_owned_current_full' and by[k]['owner']==2 for k in (40,43,44))
  assert all(by[k]['state']=='native_owned_current_partial' for k in (46,47,48))
  rows.append({'tick':tick,'raw':R(b),'rows':a,'actual_current_cells_verified':True})
 crows={}
 for c in (2,4,6):
  d=Path(counts)/str(c);b=(d/'receipt.json').read_bytes();r=json.loads(b)
  assert r['checks']==16 and r['failures']==[] and r['native_only'] and not r['public'] and not r['webgpu_rendered'] and r['arm']==str(c) and r['lineage']==3
  assert (d/'actual.exit').read_text().strip()=='0' and not re.search(r'(^|\s)(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)',(d/'actual.log').read_text(),re.M)
  v=r['result'];assert v['actual_count_scope']==c;ss=v['actual_v281_count_scope_samples'];assert [s['tick']for s in ss]==[1,20,40] and all(s['actual_off_on_off'] and s['actual_scope_field']==(c==4) and not s['actual_on_rows'] and re.fullmatch('[0-9a-f]{64}',s['normalized_off_sha256']) for s in ss)
  if check_local_hashes:assert H(b)=={2:'02990bc2732d53799e6d264edd0472c51304452b131a7c8f74d4ecb5b21dca83',4:'fca5db2361bc5e3d45e5fcbe4de2b9350936146d9126da6a4cf356b2508bd20b',6:'a287d935876d3ea29863168e8fe96046ba2965286dc2a62077fb772d2d7310cf'}[c]
  crows[str(c)]={'receipt':R(b),'log':R((d/'actual.log').read_bytes()),'checks':16,'samples':ss}
 if check_local_hashes:assert H(rb)=='6a6223f96fe123a47f0ba5e1965518fe1cc072bfd8141ee129dd00c3359b61f9'
 return {'wire_receipt':R(rb),'wire_log':R((p/'actual.log').read_bytes()),'wire_checks':120,'wire_raw_packets':rows,'count_checks':48,'counts':crows,'actual_zero_engine_exit_all':True,'actual_strict_logs_clean':True}
if __name__=='__main__':
 out=audit(sys.argv[1],sys.argv[2],len(sys.argv)>3 and sys.argv[3]=='--local')
 print(json.dumps(out,sort_keys=True,indent=2))
