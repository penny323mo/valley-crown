/** Exact private native current outpost attachment role, not an art fallback. */
const F=(ok,m)=>{if(!ok)throw Error('HOLD actual outpost stock presentation '+m)};
const eq=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>x===b[i]);
export function validateCurrentOutpostStockPresentation(s,enabled=false){
 F(typeof enabled==='boolean','explicit boolean profile');
 if(!s?.active||!enabled){F(!Object.hasOwn(s??{},'outpost_stock_presentation'),'unexpected inactive/opt-out wire');return {rows:[],byId:new Map()};}
 const t=s.terrain,p=s.outpost_stock_presentation;
 F(s.lineage===3&&s.seat===0&&t?.hex===false&&t.radius===128&&t.width===257&&Math.abs(t.cell_m-.85)<1e-6,'exact private Timber4 scope');
 F(p?.schema==='vc-r281-current-outpost-stock-presentation/1'&&p.eligible===true&&p.valid===true&&p.public===false&&Array.isArray(p.rows)&&p.rows.length<=64&&Object.keys(p).sort().join(',')==='eligible,public,rows,schema,valid','actual valid compact current-only source');
 const byId=new Map(),wild=new Set((s.stock_art_current?.rows??[]).map(x=>x.id)),other=new Set((s.nonwood_stock_art_current?.rows??[]).map(x=>x.id));
 for(const r of p.rows){
  F(Object.keys(r).sort().join(',')==='actual_current_support_cells,actual_support_cell_count,actual_support_full_current,cell,id,kind,left,native_marker_visible,native_root_scale,owner,role,state'&&Number.isSafeInteger(r.id)&&!byId.has(r.id)&&!wild.has(r.id)&&!other.has(r.id)&&[0,1,2].includes(r.kind)&&Number.isSafeInteger(r.owner)&&r.owner>=-1&&r.owner<4&&Number.isSafeInteger(r.left)&&r.left>0&&r.role==='native_outpost_stock_attachment'&&typeof r.native_marker_visible==='boolean','exact unique source role no extra data');
  const n=s.stocks.find(x=>x.id===r.id);
  F(n&&n.kind===r.kind&&n.owner===r.owner&&n.left===r.left&&eq(n.cell,r.cell)&&Array.isArray(r.cell)&&r.cell.length===2&&r.cell.every(Number.isSafeInteger)&&Math.max(...r.cell.map(Math.abs))<t.radius,'same current raw stock');
  const i=(r.cell[1]+t.radius)*t.width+r.cell[0]+t.radius;
  F(t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]),'no hidden row');
  F(Array.isArray(r.native_root_scale)&&r.native_root_scale.length===3&&r.native_root_scale.every(x=>Number.isFinite(x)&&Math.abs(x-(r.kind===1?.4:1))<1e-5)&&r.native_marker_visible===(r.owner>=0)&&typeof r.actual_support_full_current==='boolean'&&Number.isSafeInteger(r.actual_support_cell_count)&&r.actual_support_cell_count>=0&&r.actual_support_cell_count<=64&&Array.isArray(r.actual_current_support_cells)&&r.actual_current_support_cells.length<=r.actual_support_cell_count&&r.state===(r.owner>=0?(r.actual_support_full_current?'native_owned_current_full':'native_owned_current_partial'):'native_neutral_hidden'),'actual source marker visibility and physical scale');
  const cseen=new Set();for(const c of r.actual_current_support_cells){F(Array.isArray(c)&&c.length===2&&c.every(Number.isSafeInteger)&&Math.max(...c.map(Math.abs))<t.radius&&!cseen.has(c.join(',')),'actual unique current support cell');const i=(c[1]+t.radius)*t.width+c[0]+t.radius;F(t.current[i]&&t.explored[i]&&[1,2,3].includes(t.known[i]),'private no hidden support coordinates');cseen.add(c.join(','));}
  F(r.owner<0?r.actual_support_cell_count===0&&cseen.size===0&&!r.actual_support_full_current:r.actual_support_cell_count>0&&r.actual_support_full_current===(cseen.size===r.actual_support_cell_count),'actual neutral/partial/full source support');
  byId.set(r.id,r);
 }
 return {rows:p.rows,byId};
}
