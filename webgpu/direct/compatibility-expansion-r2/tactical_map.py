"""Presentation-only tactical map transformation of a copied console.
Does not mutate source files, native requests, hidden-row filtering, or saves."""
from pathlib import Path
import hashlib
SOURCE="runtime/compatibility-resource-console.mjs"
BASE_SHA="44a6e777495da00e6257e738782a1240d79e22cbce4b4dd1b4f1da0012ae0c07"

def once(s,a,b):
    if s.count(a)!=1:
        raise ValueError("unexpected tactical-map anchor: "+a[:130])
    return s.replace(a,b,1)

def transform(s):
    # Uses exact anchors, so may be applied after unrelated UI transforms.
    s=once(s,'import {stockSymbolMap,drawResourceStock}',
             'import {RESOURCE_MARKERS,stockSymbolMap,drawResourceStock}')
    s=once(s,'const button=(label,cl)=>', '''// Tactical key is deliberately built from the same palette as actual stock marks.
function tacticalLegend(expanded=false){
 const wrap=make("div","vc-minimap-caption");
 wrap.style.cssText="display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:2px 5px;line-height:1.2;font-size:"+ (expanded?"11px":"9px")+";white-space:normal";
 const row=(symbol,label,color)=>{const item=make("span");item.style.cssText="display:inline-flex;align-items:center;gap:2px;white-space:nowrap";const mark=make("b",null,symbol);mark.style.color=color;mark.setAttribute("aria-hidden","true");item.append(mark,make("span",null,label));wrap.append(item);};
 for(const r of RESOURCE_MARKERS)row(({circle:"●",triangle:"▲",diamond:"◆"})[r.shape],r.label,r.color);
 if(expanded){row("■","我方","#a8e8ee");row("■","盟友","#a3c6a1");row("■","敵軍","#d88978");row("◇","據點","#d3d0c2");row("■","未知陣營","#c4b49a");row("▱","鏡頭","#f4e3a5");}
 return wrap;
}
const button=(label,cl)=>''')
    s=once(s,'mapbox.append(map,make("div","vc-minimap-caption","● 糧食 ▲ 木材 ◆ 鐵礦"));',
             'mapbox.append(map,tacticalLegend());')
    s=once(s,'lifeMap.width=lifeMap.height=256;lifeModal.hidden=true;lifeMap.hidden=true;lifeCard.append(lifeTitle,lifeDetail,lifeMap,lifeButtons);',
             '''lifeMap.width=lifeMap.height=256;lifeMap.style.width="min(256px, 90%, 52dvh)";lifeMap.setAttribute("role","img");lifeMap.setAttribute("aria-label","戰術地圖：已探索地形、目前可見資源與雙方單位，金色外框為鏡頭範圍");const lifeLegend=tacticalLegend(true),mapCoverage=make("p");mapCoverage.style.cssText="font-size:11px;margin:6px 0 8px;color:#d3c09c";lifeModal.hidden=true;lifeMap.hidden=true;lifeLegend.hidden=true;mapCoverage.hidden=true;lifeCard.append(lifeTitle,lifeDetail,lifeMap,lifeLegend,mapCoverage,lifeButtons);''')
    s=once(s,'lifeMap.hidden=state!=="map";','lifeMap.hidden=lifeLegend.hidden=mapCoverage.hidden=state!=="map";')
    s=once(s,'const mm=make("canvas");mm.width=mm.height=t.width;const x=mm.getContext("2d"),data=x.createImageData(t.width,t.width);',
             '''const mm=make("canvas");mm.width=mm.height=t.width;const x=mm.getContext("2d"),data=x.createImageData(t.width,t.width);let exploredCount=0,currentCount=0;''')
    s=once(s,'for(let i=0;i<t.known.length;i++){let rgb=[16,24,22];if(t.explored[i]&&[1,2,3].includes(t.known[i]))rgb=t.current[i]?[[57,76,53],[55,99,118],[123,116,88]][t.known[i]-1]:[[33,46,32],[32,54,66],[64,59,47]][t.known[i]-1];data.data.set([...rgb,255],i*4);}',
             '''for(let i=0;i<t.known.length;i++){let rgb=[14,22,24];if(t.explored[i]&&[1,2,3].includes(t.known[i])){exploredCount++;if(t.current[i])currentCount++;rgb=t.current[i]?[[77,106,66],[55,106,131],[143,128,95]][t.known[i]-1]:[[37,51,37],[29,49,60],[64,57,43]][t.known[i]-1];}data.data.set([...rgb,255],i*4);}
   mapCoverage.textContent="已探索 "+exploredCount.toLocaleString("zh-HK")+" 格 · 目前可見 "+currentCount.toLocaleString("zh-HK")+" 格";''')
    s=once(s,'for(const a of minimapRows(s)){const [x,y]=coord(a.cell);',
             '''// Draw non-interactive resources first so current unit/building markers remain legible.
  const order={stock:0,flag:1,site:2,keep:3,actor:4};
  for(const a of minimapRows(s).sort((a,b)=>(order[a.kind]??2)-(order[b.kind]??2))){const [x,y]=coord(a.cell);''')
    s=once(s,'c.fillStyle=a.kind==="stock"?"#c1b681":a.kind==="flag"?"#d3d0c2":a.own?"#a8e8ee":a.team===ownTeam?"#a3c6a1":"#d88978";',
             'c.fillStyle=a.kind==="flag"?"#d3d0c2":a.own?"#a8e8ee":!Number.isInteger(a.team)||!Number.isInteger(ownTeam)?"#c4b49a":a.team===ownTeam?"#a3c6a1":"#d88978";')
    s=once(s,'else {const w=a.kind==="keep"?5:a.kind==="site"?3:2;c.fillRect(x-w/2,y-w/2,w,w);}}',
             '''else {const w=a.kind==="keep"?6:a.kind==="site"?4:2;c.fillRect(x-w/2,y-w/2,w,w);if(a.kind==="keep"||a.kind==="site"){c.strokeStyle="#162017";c.lineWidth=.9;c.strokeRect(x-w/2,y-w/2,w,w);}}}''')
    return s

def checked_transform(package):
    raw=(Path(package)/SOURCE).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=BASE_SHA:
        raise ValueError("exact expansion resource console required")
    return transform(raw.decode())

if __name__=="__main__":
    import sys
    Path(sys.argv[2]).write_text(checked_transform(sys.argv[1]))
