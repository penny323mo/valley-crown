"""R9 native placement guidance and deterministic smoke candidate ranking.

Presentation and read-only testing only. Native preview and the second fresh
trusted tap are still the sole legality/transaction authority.
"""
from pathlib import Path

MODULE='runtime/current-placement-advice-r9.mjs'
JS=r'''
const key=c=>c.join(',');
const cell=c=>Array.isArray(c)&&c.length===2&&c.every(Number.isSafeInteger);
const eq=(a,b)=>cell(a)&&cell(b)&&a[0]===b[0]&&a[1]===b[1];
const SHA='3b35391a99f7dc22684781a4557d7e7a6890c1ad4d02b29abdbcdb4d03cc3978';
const scoped=s=>s?.active===true&&s.seat===0&&s.lineage===3&&s.terrain?.hex===false&&s.terrain.width===257&&s.terrain.radius===128&&Math.abs(s.terrain.cell_m-.85)<1e-6;
function index(t,c){return cell(c)&&Math.max(...c.map(Math.abs))<t.radius?(c[1]+t.radius)*t.width+c[0]+t.radius:-1;}
function current(s,c){const t=s.terrain,i=index(t,c);return i>=0&&!!t.current?.[i]&&!!t.explored?.[i]&&[1,2,3].includes(t.known?.[i]);}
function authority(s){
 // Exact native wire: R=current, G=reserved actual artery, B=paid court,
 // A=gate apron paint. The latter two are hints, NOT placement rules.
 const p=s?.terrain_art_current,t=s.terrain,[ox,oz]=p?.origin??[],[w,h]=p?.size??[];
 if(p?.schema!=='vc-current-terrain-art/1'||p.eligible!==true||p.source_shader_sha!==SHA||p.gate_downsample_2x2_within_current_cell!==true||Math.abs(p.cell_m-t.cell_m)>1e-6||![ox,oz,w,h].every(Number.isSafeInteger)||w<1||h<1||w>112||h>112||w*h*80>1000000)return ()=>null;
 let b;try{b=Uint8Array.from(atob(p.authority_b64),c=>c.charCodeAt(0));}catch(e){return ()=>null;}
 if(b.length!==4*w*h)return ()=>null;
 return c=>{
  if(!current(s,c)||c[0]<ox||c[0]>=ox+w||c[1]<oz||c[1]>=oz+h)return null;
  const i=((c[1]-oz)*w+c[0]-ox)*4;
  if(b[i]!==255||![b[i+1],b[i+2],b[i+3]].every(v=>v===0||v===255))return null;
  return [b[i+1]===255,b[i+2]===255,b[i+3]===255];
 };
}
function facts(s){
 const t=s.terrain,occupied=new Map(),auth=authority(s);
 const put=(c,kind)=>{if(current(s,c)){const k=key(c);if(!occupied.has(k))occupied.set(k,new Set());occupied.get(k).add(kind);}};
 const putList=(cs,kind)=>{if(Array.isArray(cs))for(const c of cs)put(c,kind);};
 for(const q of s.actors??[])put(q.cell,'actor');
 for(const q of s.sites??[]){put(q.cell,'building');putList(q.footprint,'building');}
 for(const q of s.keeps??[])if(q.alive===true)put(q.cell,'building');
 for(const q of s.stocks??[])if(q.left>0)put(q.cell,'resource');
 // Current exact stock masks and settlement cells are visible native exports.
 // Only join rows to the present same-kind live native id + location.
 for(const [p,tag] of [[s.stock_art_current,'vc-r188-current-stock-art/1'],[s.nonwood_stock_art_current,'vc-r210-current-nonwood-stock-art/1']]){
  if(p?.schema!==tag||!Array.isArray(p.rows))continue;
  for(const q of p.rows)if(q.left>0&&s.stocks.some(r=>r.id===q.id&&r.kind===q.kind&&r.owner===q.owner&&r.left===q.left&&eq(r.cell,q.cell))&&Array.isArray(q.cells)&&q.cells.every(c=>current(s,c)))putList(q.cells,'resource');
 }
 const sa=s.settlement_authority;
 if(sa?.schema==='vc-r183-settlement-authority/1'&&sa.eligible===true&&Array.isArray(sa.rows))for(const q of sa.rows){
  if(q.complete!==true||!Array.isArray(q.cells)||!q.cells.every(c=>current(s,c)))continue;
  if(q.kind==='town_center'&&(s.keeps??[]).some(r=>r.id===q.id&&r.alive===true&&r.team===q.team&&eq(r.cell,q.cell)))putList(q.cells,'building');
  else if((s.sites??[]).some(r=>r.id===q.id&&r.kind===q.kind&&eq(r.cell,q.cell)))putList(q.cells,'building');
 }
 return c=>{const i=index(t,c),a=auth(c),o=occupied.get(key(c));return {
  current:current(s,c),grass:i>=0&&t.known[i]===1,water:i>=0&&t.known[i]===2,
  reserved:!!a?.[0],court:!!a?.[1],gate:!!a?.[2],authority:!!a,
  actor:!!o?.has('actor'),building:!!o?.has('building'),resource:!!o?.has('resource')
 };};
}
export function barracksFootprint(c){const out=[];if(!cell(c))return out;for(let z=-2;z<=2;z++)for(let x=-2;x<=2;x++)if(Math.abs(x)+Math.abs(z)<=3)out.push([c[0]+x,c[1]+z]);return out;}
const CATEGORIES=['reserved','water','building','resource','actor','court','gate'];
// This is a diagnostic count of overlapping CURRENT visible facts, never a
// substitute legality predicate and never a disclosure outside current fog.
export function visiblePlacementOverlap(s,footprint){
 if(!scoped(s)||!Array.isArray(footprint)||!footprint.length||!footprint.every(c=>current(s,c)))return null;
 const lookup=facts(s),result=Object.fromEntries(CATEGORIES.map(k=>[k,0]));
 for(const c of footprint){const f=lookup(c);for(const k of CATEGORIES)if(f[k])result[k]++;}
 return result;
}
export function rejectionAdvice(s,p){
 const o=visiblePlacementOverlap(s,p?.footprint),labels={reserved:'大道保留格',water:'水面',building:'建築地基',resource:'資源點',actor:'單位',court:'既有鋪地',gate:'入口鋪地'};
 // Show proven overlaps only; court/gate paint is a visible observation,
 // not necessarily the underlying native rejection reason.
 const hard=['reserved','water','building','resource','actor'],shown=hard.filter(k=>o?.[k]>0).map(k=>labels[k]+' '+o[k]+' 格');
 if(shown.length)return {detail:'畫面可見重疊：'+shown.join('、'),flags:hard.filter(k=>o[k]>0).join(',')};
 if(o?.court||o?.gate)return {detail:'與現有鋪地／入口範圍重疊；原生未細分拒絕原因',flags:'surface-hint'};
 return {detail:'原生未細分拒絕原因；改選有完整視野、避開道路的空地',flags:'native-unspecified'};
}
// Match the retained R7 positive preview's specific opening geometry. This
// reference only RANKS a candidate; every footprint still passes live tests.
export function priorHomeLead(s){
 if(!scoped(s))return null;
 const home=s.keeps?.find(q=>q.id===s.seat&&q.alive===true),mate=s.keeps?.find(q=>q.id===1&&q.alive===true&&q.team===home?.team);
 const stock=(id,kind,c)=>s.stocks.some(q=>q.id===id&&q.kind===kind&&q.left>0&&eq(q.cell,c)&&current(s,c));
 return eq(home?.cell,[72,0])&&eq(mate?.cell,[0,72])&&stock(0,0,[57,10])&&stock(2,2,[58,-9])?[62,-10]:null;
}
export function rankHomeCandidates(s,n,{kind,excluded=[],pointOf,hit,near}){
 if(!scoped(s)||!scoped(n)||s.session!==n.session||JSON.stringify(s.view)!==JSON.stringify(n.view))return [];
 const home=s.keeps.find(q=>q.id===s.seat&&q.alive===true),liveHome=n.keeps.find(q=>q.id===n.seat&&q.alive===true);
 if(!eq(home?.cell,liveHome?.cell)||!current(s,home.cell)||!current(n,home.cell))return [];
 const lead0=priorHomeLead(s),lead1=priorHomeLead(n),lead=eq(lead0,lead1)?lead0:null,lookup=facts(s),live=facts(n);
 const h=home.cell,w=Math.max(1,Math.min(27,s.terrain.radius-1)),blocked=new Map(),out=[];
 const measure=(c)=>{
  const k=key(c);if(blocked.has(k))return blocked.get(k);
  const a=lookup(c),b=live(c);
  const v={clear:a.current&&b.current&&a.grass&&b.grass&&a.authority&&b.authority&&!a.reserved&&!b.reserved&&!a.actor&&!b.actor&&!a.building&&!b.building&&!a.resource&&!b.resource,court:!!(a.court||b.court),gate:!!(a.gate||b.gate)};
  blocked.set(k,v);return v;
 };
 // Square candidate domain centred on *stationary home keep*, not moving worker.
 // Aim in currently authorized open grass, not native reserved roads or occupied
 // masks. Planning cannot infer path/site legality; positive preview remains mandatory.
 for(let dz=-w;dz<=w;dz++)for(let dx=-w;dx<=w;dx++){
  const c=[h[0]+dx,h[1]+dz];if(Math.max(Math.abs(dx),Math.abs(dz))<7||excluded.some(x=>eq(x,c)))continue;
  if(Math.max(...c.map(Math.abs))>=s.terrain.radius-2)continue;
  let foot=[];
  if(kind==='barracks')foot=barracksFootprint(c);
  else for(let z=-1;z<=1;z++)for(let x=-1;x<=1;x++)foot.push([c[0]+x,c[1]+z]);
  const rows=foot.map(measure);if(rows.some(v=>!v.clear))continue;
  const point=pointOf(c);if(!hit(point)||near(point)<18)continue;
  // Additional perimeter clearance preference, not a condition or cost model.
  let rim=0;for(let z=-3;z<=3;z++)for(let x=-3;x<=3;x++)if(Math.max(Math.abs(x),Math.abs(z))===3&&measure([c[0]+x,c[1]+z]).clear)rim++;
  const hasLead=!!lead&&eq(c,lead),distance=Math.hypot(dx,dz);
  // Match exact R7 footprint when still currently clear; next rank stable
  // positions nearest that area, otherwise prefer broad home-side clearings.
  const d=lead?Math.hypot(c[0]-lead[0],c[1]-lead[1]):Math.abs(distance-14);
  const hints=rows.filter(v=>v.court||v.gate).length;
  const score=(hasLead?-10000:0)+d*6+hints*12-rim*.25+distance*.05;
  out.push({cell:c,point,score,basis:hasLead?'matched-r7-home-side-lead':'stable-home-current-footprint',rankEvidence:{currentBoth:true,actualReservedRoadIntersection:0,visibleExactOccupiedIntersection:0,pavedOrGatePaintHints:hints,clearPerimeterCells:rim,nativeLegalUnverified:true}});
 }
 return out.sort((a,b)=>a.score-b.score||a.cell[1]-b.cell[1]||a.cell[0]-b.cell[0]).slice(0,8);
}
'''

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R9 placement exact anchor '+a)
 return s.replace(a,b,1)

def transform_console(s):
 return once(s,'./authoritative-placement-receipt-r6.mjs','./authoritative-placement-receipt-r9.mjs')

def overlay(p):
 path=p/'runtime/authoritative-placement-receipt-r6.mjs'
 s=path.read_text()
 s=once(s,'import {worldToLogical} from "./bridge-client.mjs";','import {worldToLogical} from "./bridge-client.mjs";\nimport {rejectionAdvice} from "./current-placement-advice-r9.mjs";')
 # Never display a cached blocker hypothesis as a native reason. On green
 # and recheck, clear all prior rejection observations.
 s=s.replace('delete overlay.dataset.actualPreviewCell;text.hidden=true;','delete overlay.dataset.actualPreviewCell;delete text.dataset.r9ObservedRejection;text.hidden=true;')
 s=once(s,'text.textContent=recheck?"位置待確認 · 再點相同位置重新核實":p.legal?"原生核准位置 · 再點同格確認建造":"原生未核准位置 · 請另選空地";',
 '''delete text.dataset.r9ObservedRejection;
 if(recheck)text.textContent="位置待確認 · 再點相同位置重新核實（未付款）";
 else if(p.legal)text.textContent="原生核准位置 · 再點同格確認建造（未付款）";
 else{const advice=rejectionAdvice(s,p);text.dataset.r9ObservedRejection=advice.flags;text.textContent="原生未核准 · "+advice.detail+" · 未扣款";}''')
 s=once(s,'markNotice(s?.session??q.context.session,"neutral","位置已失效或不可核實 · 請重新選擇",null,3200);',
 '''const exactRejection=r?.accepted===false&&r.session===q.context.session;
 const reasons={preview_not_current:"完整地基未處於目前視野 · 先派單位探索，再選址",native_control_exclusion:"此處屬指令介面保留區 · 請點戰場地面",preview_worker_scope:"請只選取一名自己的村民，再選擇兵營位置",preview_scope:"目前不是此兵營建造模式 · 請重新選擇指令",not_live_input:"目前不能發出戰場指令 · 請稍後再試"};
 const msg=exactRejection&&reasons[r.reason]?reasons[r.reason]:"位置已失效或不可核實 · 請重新選擇";
 markNotice(s?.session??q.context.session,"neutral",msg+" · 未付款",null,3200);''')
 return {MODULE:JS.encode(),'runtime/authoritative-placement-receipt-r9.mjs':s.encode()}

def transform_smoke(s):
 # Keep the native preview/tap protocol; switch the query to an async import
 # of the same pure helper used for visible UX facts. No input injection.
 s=once(s,'page.wait_for_function("""({typ,worker,kind,exclude})=>{','page.wait_for_function("""async ({typ,worker,kind,exclude})=>{')
 s=once(s,"    if(typ==='worker'){\n      const cand=",'''    const advice=await import('./runtime/current-placement-advice-r9.mjs');
    if(typ==='worker'){
      const lead=advice.priorHomeLead(s),dist=q=>lead?Math.hypot(q.cell[0]-lead[0],q.cell[1]-lead[1]):0;
      const cand=''')
 s=once(s,'.sort((a,b)=>(b.mode===\'idle\')-(a.mode===\'idle\')||((b.id===5)-(a.id===5))||((b.id===4)-(a.id===4))||b.spacing-a.spacing);',
 '''.sort((a,b)=>(lead?dist(a)-dist(b):0)||(b.mode==='idle')-(a.mode==='idle')||((b.id===5)-(a.id===5))||((b.id===4)-(a.id===4))||b.spacing-a.spacing);''')
 s=once(s,"    const taken=[...s.actors,",'''    if(typ==='build'){
      const ranked=advice.rankHomeCandidates(s,n,{kind,excluded:exclude??[],pointOf:c=>project([c[0]*t.cell_m,0,c[1]*t.cell_m]),hit,near});
      return ranked.length?{...common,...ranked[0],from:row.world,rankedPreviewCandidates:ranked.map(({cell,basis,score,rankEvidence})=>({cell,basis,score,rankEvidence}))}:false;
    }
    const taken=[...s.actors,''')
 # Validate exact aimed cell with actual read-only native preview (before
 # considering it legal), and save every tested visible rejected observation.
 s=once(s,"   for _ in range(3):\n    point['type']='placement-preview';preview=tap(point);v=preview['currentBuildEvidence']['currentPlacementPreview']\n    assert v and not v['payment'] and not v['model_mutated'],preview\n    if v['legal']:break\n    rejected.append(point['cell']);point=pick('build',worker,a.kind,rejected)\n   else:raise AssertionError('No legal native preview in three bounded candidates')",
 '''   for attempt in range(3):
    point['type']='placement-preview';preview=tap(point);v=preview['currentBuildEvidence']['currentPlacementPreview']
    assert v and v['cell']==point['cell'] and v['worker']==worker and v['session']==point['session'] and not v['payment'] and not v['model_mutated'],preview
    if v['legal']:break
    rejected.append(point['cell'])
    if attempt<2:point=pick('build',worker,a.kind,rejected)
   else:raise AssertionError('No legal native preview in three distinct stable home-side candidates')''')
 return s
