// Source-only live site acquisition. Never writes engine/game state.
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
