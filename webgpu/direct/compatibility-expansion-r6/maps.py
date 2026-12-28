#!/usr/bin/env python3
"""R6 additive source: actual map topology/navigation; no new map/title admission.
The R5 native packet, authoritative commands and renderer lifecycle remain intact.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R6 map exact anchor mismatch: "+a)
    return s.replace(a,b,1)

def transform_console(s):
    for old,new in [
       ('./compatibility-strategic-atlas-r4.mjs','./compatibility-strategic-atlas-r6.mjs'),
       ('./compatibility-native-map-topology.mjs','./compatibility-native-map-topology-r6.mjs'),
       ]:
       s=once(s,old,new)
    s=once(s,
       'mapCapability,mapTransform,mapPan,paintNativeMapTerrain',
       'mapCapability,mapTransform,mapPan,paintNativeMapTerrain,mapCellCurrent,nativeMinimapRows')
    s=once(s,'const resourceSymbols=stockSymbolMap(s,current);','const resourceSymbols=stockSymbolMap(s,mapCellCurrent);')
    s=once(s,'for(const a of minimapRows(s).sort(', 'for(const a of nativeMinimapRows(s).sort(')
    # Every map uses the same physical projection and same exact pan proof; square
    # path previously used 257-wide texels (including off-map border) whereas its
    # world markers were offset half a cell. Preserve a fast RGBA square raster,
    # with precisely cropped playable field and offset matching the transform.
    s=once(s,'const cap=mapCapability(s),usePhysical=cap.ready&&cap.count!==4;if((t.hex||t.radius!==128||t.width!==257)&&!cap.ready)',
       'const cap=mapCapability(s),usePhysical=cap.ready;if(!cap.ready)')
    s=once(s,'const mm=make("canvas");mm.width=mm.height=usePhysical?size:t.width;',
       'const mm=make("canvas");mm.width=mm.height=size;')
    # Existing fallback is unreachable for valid native scope, but keep it
    # untouched as historical source to avoid changing unrelated R5 code.
    s=once(s,'const mf=usePhysical?mapTransform(s,size,size):null;',
       'const mf=mapTransform(s,size,size);')
    # No coordinate dispatch for non-admitted topology: recheck current on
    # both the rendered frame and the live native snapshot.
    line='if(x<0||x>=1||z<0||z>=1)return;const cap=mapCapability(snapshot);if(cap.ready&&cap.count!==4){if(!client.snapshot?.input_allowed||client.snapshot.session!==snapshot.session||!sameVisibleCamera())return;const p=mapPan(snapshot,x*map.width,z*map.height,map.width,map.height);if(!p)return;const rid=client.camera(p.pan,1);onGesture({type:"minimap-pan-bounded",request_id:rid,pan:p.pan});return;}if(t.hex)return;const cell=[Math.floor(x*t.width)-t.radius,Math.floor(z*t.width)-t.radius];if(!current(t,cell)||!client.snapshot?.input_allowed||client.snapshot.session!==snapshot.session||!sameVisibleCamera())return;const p=boundedMinimapPan(snapshot.view,t,cell);const rid=client.camera(p,1);onGesture({type:"minimap-pan-bounded",request_id:rid,pan:p});}));'
    new='if(!e.isTrusted||x<0||x>=1||z<0||z>=1)return;const cap=mapCapability(snapshot),live=client.snapshot,liveCap=mapCapability(live);if(!cap.ready||!liveCap.ready||cap.count!==liveCap.count||!live.input_allowed||live.session!==snapshot.session||!sameVisibleCamera())return;const p=mapPan(snapshot,x*map.width,z*map.height,map.width,map.height);if(!p||!mapCellCurrent(live.terrain,p.cell))return;const rid=client.camera(p.pan,1);onGesture({type:"minimap-pan-bounded",request_id:rid,pan:p.pan,cell:p.cell});}));'
    s=once(s,line,new)
    return s

def topology(s):
    s=once(s,'export function mapCapability(s){','const capabilityCache=new WeakMap();\nexport function mapCapability(s){\n  if(s&&capabilityCache.has(s))return capabilityCache.get(s);\n  const value=checkCapability(s);if(s&&typeof s==="object")capabilityCache.set(s,value);return value;\n}\nfunction checkCapability(s){')
    # Physical camera positioning directly from native cell, not pixel quantization.
    s=once(s,'  const [x,z]=physicalCenter(t,...cell),v=s.view;','  const pan=nativeCellPan(s,cell);return pan?{cell,pan}:null;\n}\nexport function nativeCellPan(s,cell){\n  const t=mapTopology(s);if(!mapCellCurrent(t,cell))return null;\n  const v=s.view;if(!v||!Array.isArray(v.focus)||v.focus.length!==3||!v.focus.every(finite)||!Array.isArray(v.logical_rect)||v.logical_rect.length!==4||!v.logical_rect.every(finite)||v.logical_rect[2]<=0||v.logical_rect[3]<=0)return null;\n  const [x,z]=physicalCenter(t,...cell);')
    s=once(s,'return {cell,pan:pan.map(x=>x*scale)};','const result=pan.map(x=>x*scale);return result.every(finite)?result:null;')
    # For square maps the native polygons form a contiguous raster; render from
    # exact known/current arrays with 1 texel per native cell, leaving off-domain
    # border solid ink. Raster is drawn at the corresponding map pixel bounds.
    s=once(s,'  const paths=Array.from({length:6},()=>new Path2D());let explored=0,current=0,domain=0;',
    '''  if(!t.hex){
    const side=2*t.radius-1,raw=canvas.ownerDocument.createElement("canvas");raw.width=raw.height=side;
    const gx=raw.getContext("2d",{alpha:false}),data=gx.createImageData(side,side);let explored=0,current=0;
    const rgb=[[77,106,66],[55,106,131],[143,128,95],[37,51,37],[29,49,60],[64,57,43]];
    for(let row=0;row<side;row++)for(let col=0;col<side;col++){
      const i=(row+1)*t.width+col+1,j=(row*side+col)*4,k=t.known[i],known=t.explored[i]&&[1,2,3].includes(k);
      const present=known&&!!t.current[i];if(known)explored++;if(present)current++;
      const color=known?rgb[k-1+(present?0:3)]:[14,22,24];
      data.data[j]=color[0];data.data[j+1]=color[1];data.data[j+2]=color[2];data.data[j+3]=255;
    }
    gx.putImageData(data,0,0);
    const extent=(t.radius-.5)*t.cell_m,lo=m.world(-extent,-extent),hi=m.world(extent,extent);
    ctx.imageSmoothingEnabled=false;ctx.drawImage(raw,lo[0],lo[1],hi[0]-lo[0],hi[1]-lo[1]);
    return {explored,current,domain:side*side,percentKnown:100*explored/(side*side),count:Number(topologyCount(t)),hex:false};
  }
  const paths=Array.from({length:6},()=>new Path2D());let explored=0,current=0,domain=0;''')
    # Off-domain terrain and invisible/tombstoned/depleted rows never receive a marker.
    s+='''\n// Shared marker identity and coordinate basis, incl. axial map domain.
export function nativeMinimapRows(s){
  const t=mapTopology(s),rows=[];
  for(const [kind,list] of [["keep",s.keeps],["site",s.sites],["stock",s.stocks],["flag",s.flags],["actor",s.actors]]) {
    if(!Array.isArray(list))continue;
    for(const a of list)if(mapCellCurrent(t,a.cell)&&!(kind==="keep"&&!a.alive)&&!(kind==="stock"&&a.left<=0))rows.push({kind,id:a.id,cell:a.cell,team:Number.isInteger(a.team)?a.team:null,own:kind==="actor"?a.seat===s.seat:kind==="keep"?a.id===s.seat:a.owner===s.seat});
  }
  return rows;
}
// Exact nearest currently visible native row in metric world coordinates.
export function nearestCurrentRow(s,rows){
  const t=mapTopology(s),f=s.view?.focus;if(!Array.isArray(f)||f.length!==3||!f.every(finite))return null;
  const d=a=>{const p=physicalCenter(t,...a.cell);return Math.hypot(p[0]-f[0],p[1]-f[2]);};
  return rows.filter(a=>mapCellCurrent(t,a.cell)).slice().sort((a,b)=>d(a)-d(b)||a.id-b.id)[0]??null;
}
'''
    return s

def atlas(s):
    s=once(s,"import {mapCapability,mapCellCurrent,mapTransform,mapPan} from './compatibility-native-map-topology.mjs';","import {mapCapability,mapCellCurrent,mapPan,nativeCellPan,nearestCurrentRow} from './compatibility-native-map-topology-r6.mjs';")
    s=once(s,'c.ready&&c.renderQualified&&','c.ready&&') # current rendered availability still required by mount.allowed
    s=once(s,'(s.terrain.hex?mapCellCurrent(s.terrain,c):current(s.terrain,c))','mapCellCurrent(s.terrain,c)')
    start='function nearest(s,rows){const f=s.view.focus,m=s.terrain.cell_m;return rows.slice().sort((a,b)=>Math.hypot(a.cell[0]*m-f[0],a.cell[1]*m-f[2])-Math.hypot(b.cell[0]*m-f[0],b.cell[1]*m-f[2])||a.id-b.id)[0]??null;}'
    s=once(s,start,'function nearest(s,rows){return nearestCurrentRow(s,rows);}')
    s=once(s," if(s.terrain.hex){try{return mapPan(s,px,py,side,side)}catch(_){return null;}}\n const t=s.terrain,cell=[Math.floor(px*t.width/side)-t.radius,Math.floor(py*t.width/side)-t.radius];\n return validCell(s,cell)?{cell,pan:boundedMinimapPan(s.view,t,cell)}:null;",
      " try{return mapPan(s,px,py,side,side)}catch(_){return null;}")
    s=once(s,'const pan=shown.terrain.hex?target.pan:boundedMinimapPan(client.snapshot.view,client.snapshot.terrain,target.cell);',
      'const pan=nativeCellPan(client.snapshot,target.cell);')
    s=once(s,"a1.textContent='我方可見 '+q.owned+' · 已選 '+q.selectedCount;","const cap=mapCapability(s);a1.textContent=cap.count+' 人地圖 · '+(cap.hex?'六角':'方格')+' · 我方可見 '+q.owned+' · 已選 '+q.selectedCount;")
    return s

def economy(s):
    s=once(s,'import {current,boundedMinimapPan} from "./console-contract.mjs";','import {mapCapability,mapCellCurrent,nativeCellPan,nearestCurrentRow} from "./compatibility-native-map-topology-r6.mjs";')
    s=once(s,'current(s.terrain,a.cell)','mapCellCurrent(s.terrain,a.cell)')
    s=once(s,'now.terrain.hex||!Array.isArray(now.view?.focus)','!mapCapability(shown).ready||!mapCapability(now).ready||!Array.isArray(now.view?.focus)')
    s=once(s,'const [x,,z]=now.view.focus;\n const d=a=>Math.hypot(a.cell[0]*now.terrain.cell_m-x,a.cell[1]*now.terrain.cell_m-z);\n const a=candidates(live).filter(a=>shownIds.has(a.id)).sort((a,b)=>d(a)-d(b)||a.id-b.id)[0];\n if(!a)return null;\n return {id:a.id,pan:boundedMinimapPan(now.view,now.terrain,a.cell)};',
    'const a=nearestCurrentRow(now,candidates(live).filter(a=>shownIds.has(a.id)));\n if(!a)return null;const pan=nativeCellPan(now,a.cell);\n return pan?{id:a.id,pan}:null;')
    s=once(s,'const canFocus=renderReady&&!s.hud.pending&&!s.terrain.hex;','const canFocus=renderReady&&!s.hud.pending&&mapCapability(s).ready;')
    return s

def overlay(p):
    p=Path(p)
    sources=[('compatibility-native-map-topology.mjs','compatibility-native-map-topology-r6.mjs',topology),
      ('compatibility-strategic-atlas-r4.mjs','compatibility-strategic-atlas-r6.mjs',atlas)]
    return {'runtime/'+dst:transform((p/'runtime'/src).read_text()).encode() for src,dst,transform in sources}

def apply(root):
    """Standalone only writes new files; R6 coordinator handles manifest/console route."""
    p=Path(root)
    if (p/'package').is_dir():p=p/'package'
    for rel,data in overlay(p).items():
        dest=p/rel
        if dest.exists():raise FileExistsError(dest)
        dest.write_bytes(data)
