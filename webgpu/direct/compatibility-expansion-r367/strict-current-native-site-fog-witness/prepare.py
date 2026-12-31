from pathlib import Path
import json,hashlib,ast,subprocess,re
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r366-next-six-compact-barracks-witness-prep';S=W/'vc-r361-integrated-private-source/project';H=W/'vc-r361-six-paid-house-stages-browser-proof/receipt.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();read=lambda p:json.loads(p.read_text())
assert sha(B/'source-receipt.json')=='65970a3e52e24e6d6267feae13fddce1d1af151c87e6af5cd7e6d43b65432b93';orig=read(B/'source-receipt.json')
for k,v in orig['files'].items():assert sha(B/k)==v
assert sha(H)=='921d96213a1594e3fa45e38b186a9aa863baf84dd9cd5c9d4785c0fee5cf9aa9'
j=read(H);q=j['receipts']['inspect_completed_house_actual_current_route'];n=q['n'];r=q['r'];site=j['actual_r312_paid_site_event_time']['native_site'];roof=n['r301_native_hud']['r341_native_house_thatch']['r355_current_eligibility_diagnostic'];row,=[x for x in roof['actual_rows'] if x['site']==site['id']]
assert j['failure']=="RuntimeError('actual current native fog visible site centre')" and not j['actual_authoritative_site_completion_pass'] and 'inspect_completed_house' not in j['touches'] and j['actual_r312_paid_site_event_time']['observed_bank_delta']==[0,45,0]
assert site['id']==5 and site['cell']==[45,-106] and site['footprint_count']==13 and row['actual_owner']==0 and row['actual_done'] and row['actual_center_current_visible'] and row['actual_current_visible_footprint_count']==row['actual_footprint_count']==13 and roof['actual_tick']==n['tick']==234 and n['actual_model_instance']==r['model_instance'] and n['route_epoch']==r['epoch'] and 0<=q['sixAge']<=1500
assert r['viewport']==[0,0,*n['viewport']] and n['viewport']==[960,540]
# Actual native exact index and strict event-time whole-footprint visibility.
assert 'return (p.y+radius)*width+p.x+radius' in (S/'frontier_map_layout.gd').read_text()
assert 'if footprint.is_empty() or footprint.size()>128 or not footprint.all(func(c):return visible_now(c) and sim._visible(seat,c)):return {}' in (S/'frontier_r46_parallel_fronts_view.gd').read_text()
assert 'return sim.map.distance(p)<sim.map.radius and sight_now[sim.map.index(p)]!=0' in (S/'frontier_team_view.gd').read_text()
for k in ('compact.js','observe.js','proof-gates.mjs','webgl-actual-target-witness.js'):(D/k).write_bytes((B/k).read_bytes())
js='''// Source-only live site acquisition. Never writes engine/game state.
// The raw native fog bytes are redacted from stored receipts; return only
// the exact already-paid owned site's 19 current footprint byte values.
function exactPaidSiteFog(r,n,now,cfg){
 const out={qualified:false,reason:'unqualified',observed_browser_ms:now};
 if(!sixActive(r,n,now)||!r.input_allowed||!n.input_allowed||n.pending!==''||r.model_instance!==cfg.model||n.actual_model_instance!==cfg.model||r.epoch!==cfg.epoch||n.route_epoch!==cfg.epoch){out.reason='current_native_route_or_input';return out;}
 const s=cfg.site,c=s?.cell,rows=s?.footprint;
 if(s?.owner!==0||s.kind!=='barracks'||s.legacy_pad!==false||!Number.isInteger(s.id)||!Array.isArray(c)||c.length!==2||!c.every(Number.isInteger)||s.footprint_count!==19||!Array.isArray(rows)||rows.length!==19||!rows.every(x=>Array.isArray(x)&&x.length===2&&x.every(Number.isInteger))){out.reason='exact_paid_site_identity';return out;}
 const expected=[[-2,0],[-2,1],[-2,2],[-1,-1],[-1,0],[-1,1],[-1,2],[0,-2],[0,-1],[0,0],[0,1],[0,2],[1,-2],[1,-1],[1,0],[1,1],[2,-2],[2,-1],[2,0]].map(x=>x.join(',')).sort();
 if(!same(rows.map(x=>[x[0]-c[0],x[1]-c[1]].join(',')).sort(),expected)){out.reason='exact_compact_19_offset_identity';return out;}
 if(n.width!==337||n.radius!==168||n.fog_size!==337*337||n.hex!==true||typeof n.current_b64!=='string'){out.reason='native_fog_identity';return out;}
 let raw;try{raw=atob(n.current_b64)}catch(e){out.reason='native_fog_decode';return out;}
 if(raw.length!==n.fog_size){out.reason='native_fog_length';return out;}
 const samples=[];
 for(const cell of rows){const [x,y]=cell;if(Math.max(Math.abs(x),Math.abs(y),Math.abs(x+y))>=n.radius){out.reason='not_native_map_cell';return out;}
   const ix=(y+n.radius)*n.width+x+n.radius,v=raw.charCodeAt(ix);if(!Number.isInteger(v)||v<=0){out.reason='native_current_footprint_hidden';return out;}samples.push({cell,index:ix,current_visibility_byte:v});}
 const center=samples.find(x=>same(x.cell,c));if(!center){out.reason='center_missing';return out;}
 return {qualified:true,reason:'same_current_native_raw_center_and_whole_paid_footprint',site:s.id,cell:c,samples,center,footprint_count:19,model:n.actual_model_instance,epoch:n.route_epoch,route_tick:r.tick,native_tick:n.tick,route_age_ms:now-r.published_browser_ms,six_age_ms:now-n.published_browser_ms,width:n.width,radius:n.radius,fog_size:n.fog_size,observed_browser_ms:now,actual_no_input_or_authority_mutation:true};
}
function siteInspectionCandidate(cfg){
 const now=performance.now(),r=window.ValleyCrownR222NativeRoute,n=window.ValleyCrownR122SixNativeReadback,d=window.ValleyCrownR291NativeTouchDispatch,c=document.getElementById('canvas');
 const fog=exactPaidSiteFog(r,n,now,cfg);
 if(!fog.qualified||!d||d.model!==cfg.model||d.route_epoch!==cfg.epoch||!Number.isInteger(d.last_serial)||!c||!same(n.ground,cfg.ground)||!Array.isArray(n.viewport)||n.viewport.length!==2||!n.viewport.every(x=>Number.isFinite(x)&&x>0)||!same(r.viewport,[0,0,...n.viewport]))return null;
 const g=n.ground,cell=cfg.site.cell,logical=g.origin_point.map((v,i)=>v+(cell[0]-g.origin_cell[0])*g.q_axis[i]+(cell[1]-g.origin_cell[1])*g.r_axis[i]);
 if(!logical.every(Number.isFinite)||!Array.isArray(n.world_input_exclusions)||n.world_input_exclusions.some(([x,y,w,h])=>x<=logical[0]&&logical[0]<=x+w&&y<=logical[1]&&logical[1]<=y+h))return null;
 const rect=c.getBoundingClientRect(),v=r.viewport,p=[rect.x+(logical[0]-v[0])*rect.width/v[2],rect.y+(logical[1]-v[1])*rect.height/v[3]];
 if(c.width!==1280||c.height!==720||!same([rect.x,rect.y,rect.width,rect.height],[0,0,1280,720])||p.some((x,i)=>!Number.isFinite(x)||x<32||x>[1280,720][i]-32)||document.elementFromPoint(...p)?.id!=='canvas')return null;
 const style=getComputedStyle(c),gl=window.__vcR284GL,draw=window.__r127GLWitness;
 if(style.visibility!=='visible'||style.display==='none'||Number(style.opacity)!==1||!gl||gl.isContextLost()||!same([gl.drawingBufferWidth,gl.drawingBufferHeight],[1280,720])||!draw||!(draw.actualAnyDrawCount>0)||now-draw.actualAnyLastDrawBrowserMs<0||now-draw.actualAnyLastDrawBrowserMs>1500)return null;
 return {point:p,logical,site_fog:fog,ground:g,serial:d.last_serial,event_count:(window.__vcR284Touches??[]).length,route_sequence:r.sequence,model:cfg.model,epoch:cfg.epoch,actual_dom_canvas_hit:true,actual_current_native_source_no_mutation:true,observed_browser_ms:now};
}
'''
(D/'site-inspection.js').write_text(js)
s=(B/'capture_once.py').read_text()
a=s.index('    fog=page.evaluate(');z=s.index('\n    actual=visible_site',a)
s=s[:a]+'''    # The prior separate evaluation raced the selected fresh publication.
    # Re-acquire exact live raw center AND 19 footprint bytes, same native
    # model/epoch, current visibility and same projection in a single browser
    # callback. No extra evaluation/logging/persistence before one real touch.
    cfg={'model':same[1],'epoch':same[2],'site':site,'ground':g}
    expr='()=>{'+gates+(D/'site-inspection.js').read_text()+';return siteInspectionCandidate('+json.dumps(cfg,separators=(',',':'))+');}'
    need(label not in out['touches'],'one physical site inspection attempt')
    try:target=page.wait_for_function(expr,timeout=min(25000,int((deadline-time.monotonic())*1000)),polling='raf').json_value()
    except Exception as exc:
     out['blocked_phase']=label+'_fresh_site_visibility_acquisition';out['actual_current_site_visibility_HOLD']=repr(exc);persist();raise
    fog=target['site_fog'];need(fog['qualified'] and fog['site']==site['id'] and fog['cell']==cell and fog['model']==same[1] and fog['epoch']==same[2] and fog['footprint_count']==19 and exact_compact_barracks_rows(cell,[x['cell'] for x in fog['samples']]) and all(x['current_visibility_byte']>0 for x in fog['samples']) and fresh(fog['route_age_ms']) and fresh(fog['six_age_ms']) and target['ground']==g and target['actual_dom_canvas_hit'],'exact current native raw site centre and footprint acquisition')
    serial=target['serial'];before=target['event_count']
    page.touchscreen.tap(*target['point'])
    out['touches'][label]={'point':target['point'],'target':target,'actual_no_intervening_action':True,'actual_site_visibility_pre_touch_qualified':True};persist()
    obs_after=wait(label+'_events',lambda x:len(x['events'])>=before+2,15);ev=obs_after['events'][before:]
    out['touches'][label]['events']=ev;persist();need(len(ev)==2 and [x['type'] for x in ev]==['pointerdown','pointerup'] and all(x['trusted'] and x['pointerType']=='touch' and x['target']=='canvas' and x['domHit'] for x in ev) and all(x['model']==same[1] and x['sixModel']==same[1] and x['routeEpoch']==same[2] for x in ev) and ev[0]['at']>=target['observed_browser_ms'],'one trusted native site touch, actual event identity')
    z=wait(label+'_native_pair',lambda x:native_pair(x,serial,ev,same[1],same[2]) is not None,35);pair=native_pair(z,serial,ev,same[1],same[2]);out['touches'][label]['actual_native_dispatch_pair']=pair;persist()'''+s[z:]
# Strict event-time current site still same exact paid native ID+all footprint;
# retain no game-side change. The shared exclusive consumed marker prevents
# accidentally launching both old and corrected witness against same build.
s=s.replace("with (D/'single-local-witness-consumed.json').open('x')", "with (W/'vc-r366-next-six-compact-barracks-witness-prep/single-local-witness-consumed.json').open('x')")
assert "actual=visible_site(pair[-1]['after'],site['id']);need(actual and actual.get('cell')==site['cell'] and actual.get('footprint')==site['footprint']" in s
(D/'capture_once.py').write_text(s);ast.parse(s)
seal=(B/'seal_witness_pins.py').read_text();seal=seal.replace("q=read(Q);base=", "need(sha(HOUSE)=='921d96213a1594e3fa45e38b186a9aa863baf84dd9cd5c9d4785c0fee5cf9aa9','exact finalized R361 original visibility HOLD')\nq=read(Q);base=")
(D/'seal_witness_pins.py').write_text(seal);ast.parse(seal)
# Pure syntactic + synthetic JS contract tests, not actual browser or fog.
# Mock exact valid source geometry and check hidden single cell and stale input.
mock='''\nconst same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);const sixActive=(r,n,t)=>t-r.published_browser_ms>=0&&t-r.published_browser_ms<=1500&&t-n.published_browser_ms>=0&&t-n.published_browser_ms<=1500;const c=[45,-106],off=[[-2,0],[-2,1],[-2,2],[-1,-1],[-1,0],[-1,1],[-1,2],[0,-2],[0,-1],[0,0],[0,1],[0,2],[1,-2],[1,-1],[1,0],[1,1],[2,-2],[2,-1],[2,0]],site={id:5,owner:0,kind:'barracks',legacy_pad:false,cell:c,footprint_count:19,footprint:off.map(p=>[c[0]+p[0],c[1]+p[1]])};const cfg={model:'native',epoch:1,site};const r={model_instance:'native',epoch:1,tick:234,published_browser_ms:1000,input_allowed:true},n={actual_model_instance:'native',route_epoch:1,tick:234,published_browser_ms:1000,input_allowed:true,pending:'',width:337,radius:168,hex:true,fog_size:113569};const pixels=Buffer.alloc(113569);for(const [x,y] of site.footprint)pixels[(y+168)*337+x+168]=255;n.current_b64=pixels.toString('base64');const need=(x,m)=>{if(!x)throw Error(m)};need(exactPaidSiteFog(r,n,1100,cfg).qualified,'mock positive');need(!exactPaidSiteFog(r,n,2600,cfg).qualified,'mock stale');need(!exactPaidSiteFog(r,n,1100,{...cfg,epoch:2}).qualified,'mock wrong epoch');need(!exactPaidSiteFog(r,n,1100,{...cfg,site:{...site,footprint_count:43}}).qualified,'mock wide footprint');pixels[(site.footprint[0][1]+168)*337+site.footprint[0][0]+168]=0;n.current_b64=pixels.toString('base64');need(!exactPaidSiteFog(r,n,1100,cfg).qualified,'mock hidden edge');console.log('synthetic contract 5/5 PASS');'''
p=subprocess.run(['node','-e',js+mock],capture_output=True,text=True);assert p.returncode==0,p.stderr
for x in ('compact.js','observe.js','site-inspection.js','proof-gates.mjs','webgl-actual-target-witness.js'):
 p=subprocess.run(['node','--check',str(D/x)],capture_output=True,text=True);assert p.returncode==0,p.stderr
receipt=dict(orig);receipt.update(schema='vc-r367-future-r366-six-site-fog-fresh-acquisition-source/1',prior_R366_witness_prep_sha256=sha(B/'source-receipt.json'),actual_R361_house_visibility_hold_receipt_sha256=sha(H),actual_R361_paid_site_readback={'native_site':site['id'],'cell':site['cell'],'footprint_count':13,'native_tick':234,'same_model_and_epoch':True,'route_age_ms':q['routeAge'],'six_age_ms':q['sixAge'],'native_readonly_roof_observer_done':True,'native_readonly_center_visible':True,'native_readonly_full_current_footprint_count':13,'actual_exact_fee':[0,45,0],'actual_no_postcompletion_inspection_touch':True,'actual_route_viewport_xywh':r['viewport'],'actual_native_viewport_wh':n['viewport'],'actual_roof_2k_bind':False},actual_original_fog_index_source_unchanged=True,actual_prior_raw_fog_bytes_not_retained_in_receipt=True,actual_split_call_false_reason_unobserved=True,actual_native_fog_logic_changed=False,source_only_strict_current_raw_fog_entire_paid_19_footprint=True,source_only_no_extra_browser_RPC_before_touch=True,source_only_native_event_time_full_visibility_guard_preserved=True,synthetic_js_contract_5_of_5=True,actual_browser=False,files={x.name:sha(x) for x in D.iterdir() if x.is_file() and x.name not in ('source-receipt.json','source-preflight-result.json','README.md')});(D/'source-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
print('PASS',sha(D/'source-receipt.json'))
