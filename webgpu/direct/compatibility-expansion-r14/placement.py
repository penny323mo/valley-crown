"""R14 constrained tactical atlas: complete current square and safe touch mapping.

Source-only UI overlay. No new native commands, map generation, fog disclosure
or resource authority. R13's exact native supply and both modes are preserved.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R14 atlas anchor "+a[:120])
    return s.replace(a,b,1)

def transform_console(s):
    return once(s,'./compatibility-strategic-atlas-r13.mjs','./compatibility-strategic-atlas-r14.mjs')

CSS = r"""
/* The parent must have an explicit minmax(0,1fr) track: a percentage card
   inside an auto grid track formerly resolved against its own canvas's
   intrinsic height and clipped below the bottom of the phone. */
.vc-battle .vc-strategic-atlas{grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(0,1fr);min-width:0;min-height:0;overflow:hidden;touch-action:pan-y;}
.vc-battle.vc-atlas-open-r14{touch-action:pan-y}
.vc-atlas-card{width:100%;max-width:720px;height:100%;max-height:430px;min-width:0;min-height:0;overflow:hidden;grid-template-rows:minmax(44px,auto) minmax(0,1fr) auto;gap:6px}
.vc-atlas-grid{grid-template-rows:minmax(0,1fr);grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);min-width:0;min-height:0;overflow:hidden}
.vc-atlas-mapbox{display:grid;grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(0,1fr) auto;overflow:hidden;min-width:0;min-height:0;place-items:stretch}
.vc-atlas-mapstage-r14{position:relative;min-width:0;min-height:0;overflow:hidden;background:#0b1614;touch-action:none}
.vc-atlas-mapstage-r14>.vc-atlas-map{position:absolute;inset:0;width:100%;height:100%;max-width:none;max-height:none;object-fit:contain;object-position:center center;border:0;padding:0;touch-action:none}
.vc-atlas-legend-r14{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:3px 11px;padding:3px 5px;color:#d6dbc7;background:#152320;border-top:1px solid #594c36;font-size:10px;line-height:1.25;text-align:center}
.vc-atlas-legend-r14 span{white-space:nowrap}
.vc-atlas-sidebar{min-width:0;min-height:0;overflow-x:hidden;overflow-y:auto;overscroll-behavior:contain;touch-action:pan-y;-webkit-overflow-scrolling:touch;scrollbar-width:thin;scrollbar-color:#968251 transparent}
.vc-atlas-sidebar>.vc-atlas-sub,.vc-atlas-sidebar>.vc-supply-mode-r13,.vc-atlas-sidebar>.vc-supply-brief-r13,.vc-atlas-sidebar>.vc-atlas-actions{flex-shrink:0}
.vc-atlas-card .vc-atlas-action{border-left:3px solid var(--vc-atlas-resource,#786947)}
.vc-atlas-card .vc-atlas-action:focus-visible,.vc-atlas-card button:focus-visible{outline:2px solid #ecd08a;outline-offset:-2px}
.vc-atlas-foot{min-width:0;overflow-wrap:anywhere;line-height:1.25}
@media(orientation:portrait){
 .vc-atlas-card{max-height:680px}
 .vc-atlas-grid{grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(0,1.3fr) minmax(0,1fr)}
 .vc-atlas-mapbox{min-height:0}
 .vc-atlas-sidebar{max-height:none}
 .vc-atlas-actions{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media(max-height:340px) and (orientation:landscape){
 .vc-atlas-card{gap:3px;padding:4px}
 .vc-atlas-grid{gap:5px}
 .vc-atlas-head strong{font-size:15px}
 .vc-atlas-head small{display:none}
 .vc-atlas-legend-r14{font-size:9px;padding:2px 3px;gap:2px 7px}
 .vc-atlas-foot{font-size:9px}
}
@media(max-width:350px) and (orientation:portrait){
 .vc-atlas-card{gap:4px;padding:5px}
 .vc-atlas-head strong{font-size:16px}
 .vc-atlas-head small{font-size:9px}
}
"""
POINTER = r"""
// Convert CSS coordinates to the exact intrinsic 256px square drawn by
// object-fit:contain. Reject outside/letterbox or altered geometry; do not
// normalize against the surrounding portrait/landscape rectangle.
export function atlasSquarePoint(rect,clientX,clientY,intrinsic=256){
 const {left,top,width,height}=rect??{};
 if(![left,top,width,height,clientX,clientY,intrinsic].every(validNum)||width<=0||height<=0||intrinsic<=0)return null;
 const side=Math.min(width,height),x=clientX-left-(width-side)/2,y=clientY-top-(height-side)/2;
 if(x<0||y<0||x>=side||y>=side)return null;
 return [x*intrinsic/side,y*intrinsic/side];
}
function atlasRectStable(a,b){return ['left','top','width','height'].every(k=>validNum(a?.[k])&&validNum(b?.[k])&&Math.abs(a[k]-b[k])<.75);}
"""

def atlas(s):
    s=once(s,"const CSS=`",POINTER+"\nconst CSS=`")
    s=once(s,"` ;\nexport function mountStrategicAtlas", "`;\nexport function mountStrategicAtlas") if "` ;\nexport function mountStrategicAtlas" in s else s
    s=once(s,"`;\nexport function mountStrategicAtlas(",CSS+"\n`;\nexport function mountStrategicAtlas(")
    s=once(s,"overlay.setAttribute('aria-label','即時戰術導航');","overlay.setAttribute('aria-label','即時戰術導航');overlay.setAttribute('aria-modal','true');overlay.dataset.atlasLayout='r14-constrained';")
    s=once(s,"mapwrap.append(large);","""const mapstage=elem('div','vc-atlas-mapstage-r14'),legend=elem('div','vc-atlas-legend-r14');mapstage.append(large);
 for(const r of RESOURCE_MARKERS){const icon=({circle:'●',triangle:'▲',diamond:'◆'})[r.shape],mark=elem('span','',icon+' '+r.label);mark.style.color=r.color;legend.append(mark);}
 legend.append(elem('span','','金圈：近域 · 金框：鏡頭'));
 mapwrap.append(mapstage,legend);""")
    s=once(s,"b.append(n,v);b.disabled=true;actions.append(b);","b.append(n,v);b.disabled=true;const marker=RESOURCE_MARKERS.find(r=>r.key===key);if(marker)b.style.setProperty('--vc-atlas-resource',marker.color);actions.append(b);")
    s=once(s,"let shown=null,session=null,lastKey='',origin='home';","let shown=null,session=null,lastKey='',origin='home',finger=null;")
    s=once(s,"function dismiss(focus=false){overlay.hidden=true;session=null;lastKey='';resetGesture();",
        "function dismiss(focus=false){overlay.hidden=true;host.classList.remove('vc-atlas-open-r14');finger=null;session=null;lastKey='';resetGesture();")
    s=once(s,"origin='home';overlay.hidden=false;lastKey='';paint(shown);","origin='home';overlay.hidden=false;host.classList.add('vc-atlas-open-r14');side.scrollTop=0;lastKey='';paint(shown);")
    s=once(s,"let finger=null;large.addEventListener('pointerdown',e=>{if(!e.isTrusted||!e.isPrimary||!allowed())return;finger={id:e.pointerId,x:e.clientX,y:e.clientY,session:shown.session};large.setPointerCapture(e.pointerId);});",
        """large.addEventListener('pointerdown',e=>{if(!e.isTrusted||!e.isPrimary||!allowed())return;
  const rect=large.getBoundingClientRect();if(!atlasSquarePoint(rect,e.clientX,e.clientY,large.width))return;
  finger={id:e.pointerId,x:e.clientX,y:e.clientY,session:shown.session,rect};large.setPointerCapture(e.pointerId);});""")
    s=once(s,"""  // object-fit: contain preserves the native square map centered in canvas.
  const r=large.getBoundingClientRect(),side=Math.min(r.width,r.height);if(side<=0)return;const x=e.clientX-r.left-(r.width-side)/2,y=e.clientY-r.top-(r.height-side)/2;dispatch(atlasTarget(shown,x,y,side),'map');});""",
        """  const r=large.getBoundingClientRect();if(!atlasRectStable(f.rect,r))return;
  const p=atlasSquarePoint(r,e.clientX,e.clientY,large.width);if(p)dispatch(atlasTarget(shown,p[0],p[1],large.width),'map');});""")
    return s

def overlay(p):
    d=Path(p)/'runtime'
    return {'runtime/compatibility-strategic-atlas-r14.mjs':atlas((d/'compatibility-strategic-atlas-r13.mjs').read_text()).encode()}
