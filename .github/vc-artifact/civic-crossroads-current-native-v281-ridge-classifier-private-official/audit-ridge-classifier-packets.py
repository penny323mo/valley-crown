from pathlib import Path
import hashlib,json,base64,struct,sys,re
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)}
W,C=map(Path,sys.argv[1:]);rows={}
wire=(W/'receipt.json').read_bytes();p=json.loads(wire);assert H(wire)=='6a6223f96fe123a47f0ba5e1965518fe1cc072bfd8141ee129dd00c3359b61f9' and p['checks']==120 and not p['failures'] and p['native_only'] and not p['public']
for d in [W,*[C/str(k)for k in (2,4,6)]]:
 assert (d/'actual.exit').read_text().strip()=='0' and not re.search(r'(^|\s)(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)',(d/'actual.log').read_text(),re.M)
legacy=[]
for t in (175,181,183,186):
 b=(W/f'actual-r281-wire-tick{t}-on.json').read_bytes();f=json.loads(b);assert f['tick']==t and f['outpost_stock_presentation']['valid']
 a=f['outpost_stock_presentation']['rows'];by={r['id']:r for r in a}
 if t==181:assert all(by[k]['state']=='native_neutral_hidden' for k in (40,43,44))
 if t in (183,186):assert all(by[k]['state']=='native_owned_current_full' and by[k]['owner']==2 for k in (40,43,44))
 legacy.append({'tick':t,**R(b)})
for c,checks,times,n in [(2,526,[1,47,102],69),(4,533,[1,64,142],68),(6,654,[1,50,109],67)]:
 d=C/str(c);b=(d/'receipt.json').read_bytes();v=json.loads(b);assert v['checks']==checks and not v['failures'] and v['arm']==str(c) and v['lineage']==3 and v['native_only'] and not v['public'] and not v['webgpu_rendered']
 r=v['result'];assert r['actual_count']==c and r['actual_v281_source_preserved'] and r['actual_ridge_private_native_wire'] and not r['actual_renderer_or_webgpu']
 stages=[]
 for stage,tick,count in zip(('home','revealed','retreated'),times,(0,n,0)):
  tag='ridge-'+stage;x=(d/(tag+'-native-packet.json')).read_bytes();pr=json.loads(x);rr=r[tag];assert H(x)==rr['packet_sha'] and pr['tick']==rr['tick']==tick and rr['cells']==count and not rr['native_image_captured']
  q=pr['native_ridge_art_current'];assert q['schema']=='vc-current-native-civic-ridge/1' and q['eligible'] and q['source_current_only'] and q['map_count']==c and q['native_hex']==(c==6) and q['current_cells']==count and q['stride']==(228 if c==6 else 164)
  data=base64.b64decode(q['data_b64'],validate=True);assert len(data)==q['stride']*count and H(data)==q['row_sha256']==rr['rows_sha']
  terrain=pr['terrain'];mask=base64.b64decode(terrain['current_b64'],validate=True)
  ids=[struct.unpack_from('<I',data,i)[0] for i in range(0,len(data),q['stride'])];assert len(set(ids))==count and ids==rr['ids'] and all(0<=i<len(mask) and mask[i]>0 for i in ids)
  if c==4:assert pr['outpost_stock_presentation']['valid']
  else:assert 'outpost_stock_presentation' not in pr
  stages.append({'stage':stage,'tick':tick,'rows':count,'actual_current_mask_exact':True,'packet':R(x),'rows_sha256':H(data)})
 if c==4:
  a=r['ridge-revealed-source-classification'];assert [x['id']for x in a['masked_current']]==[62,66,70,74] and [x['source_art_rows']for x in a['masked_current']]==[1,1,1,0] and [x['current_full']for x in a['masked_current']]==[True,True,True,False] and all(x['mask_cell_count']==9 and not x['actual_native_marker_visible'] for x in a['masked_current'])
  assert [x['id']for x in a['unmasked_attachment_rows']]==[47] and a['unmasked_attachment_rows'][0]['state']=='native_neutral_hidden'
  raw=json.loads((d/'ridge-revealed-native-packet.json').read_bytes());assert {x['id']for x in raw['outpost_stock_presentation']['rows']}=={47}
  ordinary={x['id']for x in raw['stock_art_current']['rows']}|{x['id']for x in raw['nonwood_stock_art_current']['rows']};assert {62,66,70}<=ordinary and 74 not in ordinary
 rows[str(c)]={'receipt':R(b),'log':R((d/'actual.log').read_bytes()),'checks':checks,'stages':stages}
 if c==4:rows[str(c)]['actual_masked_source_classifier']=a
print(json.dumps({'actual_native_only':True,'public':False,'actual_all_package_native_source_scope':True,'actual_prior_legacy_wire_receipt_byte_exact':R(wire),'actual_wire_checks':120,'actual_wire_raw':legacy,'actual_ridge_checks':1713,'actual_total_checks':1833,'actual_arms':rows,'actual_clean_exit_all':True},sort_keys=True,indent=2))
