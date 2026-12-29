"""R23 one joined field command console: no new game actions or authority."""
from pathlib import Path
def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R23 HUD anchor {s.count(a)} {a[:90]}')
    return s.replace(a,b,1)
MODULE=r'''
import {commandDeckContext} from "./compatibility-command-desk-r20.mjs";
import {mapCapability,mapCellCurrent} from "./compatibility-native-map-topology-r6.mjs";
// Render only authoritative and unique selected actors / facilities, never infer a queue,
// max HP, population cap, or a command from a descriptive name.
export function battleInstrument(s,ready,context=commandDeckContext){
 if(!ready||s?.active!==true||s.hud?.lifecycle_state!=="battle"||!mapCapability(s).ready)return null;
 const t=s.terrain;if(![t.current,t.explored,t.known].every(a=>a?.length===t.width*t.width))return null;
 const h=s.hud,c=context(s);if(!c)return null;
 if(!Array.isArray(h.commands)||!Array.isArray(h.selected))return null;
 const rows=h.commands.filter(x=>["command","grand_slot"].includes(x.method)&&typeof x.token==="string"&&x.token&&h.commands.filter(q=>q.token===x.token).length===1);
 const all=h.selected.length;
 const actorRefs=all?(s.actors??[]).filter(a=>h.selected.includes(a.id)&&a.selected===true&&a.seat===s.seat&&Number.isFinite(a.hp)&&a.hp>0&&Array.isArray(a.cell)&&a.cell.length===2&&mapCellCurrent(s.terrain,a.cell)):[];
 if(all&&(new Set(h.selected).size!==all||actorRefs.length!==all||new Set(actorRefs.map(a=>a.id)).size!==all))return null;
 const kind=h.pending?"target":c.kind==="facility"?"facility":all?"actor":"none";
 const label=kind==="target"?"選擇目標":kind==="facility"?c.title:all===1?"單位指令":all>1?"編隊 · "+all:"戰場指揮";
 const count=rows.length;
 return {kind,label,count,selected:all,category:c.category,id:c.id};
}
const text=(e,v)=>{if(e.textContent!==v)e.textContent=v};
export function mountBattleInstrument(host,bottom,deck,mapbox){
 const name=document.createElement("span");name.className="vc-r23-map-inscription";name.textContent="探索 —";name.setAttribute("aria-label","已探索地形比例未確認");
 mapbox.prepend(name);
 const update=s=>{
  const p=battleInstrument(s,true);bottom.dataset.r23Instrument=p?.kind??"hold";
  deck.dataset.r23CommandState=p?.kind??"hold";
  const head=deck.querySelector(".vc-field-action-rail>.vc-field-rail-caption");
  if(head)text(head,p?p.label+" · "+p.count+" 指令":"原生指令未核實");
  const caption=deck.querySelector(".vc-deck-caption>span");
  if(caption)text(caption,p?p.label+" · "+p.count+" 指令":"原生指令未核實");
 };
 host.classList.add("vc-r23-instrument");
 function coverage(v){const ok=Number.isFinite(v)&&v>=0&&v<=100;const copy=ok?"探索 "+v.toFixed(1)+"%":"探索 —";text(name,copy);name.setAttribute("aria-label",ok?"原生已探索領域 "+v.toFixed(1)+"%":"已探索地形比例未確認");}
 return {coverage,sync(s,ready){if(!ready){delete bottom.dataset.r23Instrument;delete deck.dataset.r23CommandState;return;}update(s);},dispose(){name.remove();host.classList.remove("vc-r23-instrument");}};
}
'''
CSS=r'''
/* Genuine RTS field furniture: connected brass-edged oak instrument, not cards.
   No canvas geometry, native input exclusion, button identity or event changes.
   Decorative frame is pointer transparent. Touch targets remain at least 44 px. */
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument{
 --r23-dark:#151b1b;--r23-wood:#3a3327;--r23-brass:#bfa276;--r23-bright:#f1d2a1;
}
.vc-battle.vc-r23-instrument .vc-top{gap:2px;align-items:start}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument :is(.vc-resources,.vc-phase,.vc-map,.vc-deck,.vc-inspector:not(.vc-empty-inspector),.vc-r9-field-launch,.vc-economy-toggle,.vc-lifetop>.vc-life-action){
 background:repeating-linear-gradient(5deg,#ead5ac08 0px,#ead5ac08 1px,transparent 1px,transparent 5px),linear-gradient(153deg,#4c4031,#2d2b23 28%,#1b2423 62%,#111a19 100%)!important;
 border:1px solid #b69665!important;border-radius:0!important;
 box-shadow:inset 0 0 0 1px #181914,inset 0 0 0 3px #8c714155,inset 0 4px #ceb17d35,0 3px 6px #080b0bb0!important;
}
.vc-battle.vc-r23-instrument .vc-map,.vc-battle.vc-r23-instrument .vc-deck,.vc-battle.vc-r23-instrument .vc-inspector{position:relative}
.vc-battle.vc-r23-instrument .vc-map::after,.vc-battle.vc-r23-instrument .vc-deck::after,.vc-battle.vc-r23-instrument .vc-inspector:not(.vc-empty-inspector)::after{
 content:"";position:absolute;inset:0;pointer-events:none;
 background:linear-gradient(135deg,#e2c086 0%,#77603d 46%,transparent 49%) top left/9px 9px no-repeat,
 linear-gradient(225deg,#e2c086 0%,#77603d 46%,transparent 49%) top right/9px 9px no-repeat,
 linear-gradient(45deg,#b49461 0%,#77603d 46%,transparent 49%) bottom left/8px 8px no-repeat,
 linear-gradient(315deg,#b49461 0%,#77603d 46%,transparent 49%) bottom right/8px 8px no-repeat;
}
.vc-battle.vc-r23-instrument .vc-r23-map-inscription{display:block;min-width:0;font:750 9px/12px "Noto Serif HK",Georgia,serif;letter-spacing:.16em;text-align:center;color:#e8ce9c;pointer-events:none}
.vc-battle.vc-r23-instrument .vc-map canvas{width:100%;border-color:#b89c6c!important;box-shadow:0 0 0 2px #171915,inset 0 0 0 1px #bfa06a!important}
.vc-battle.vc-r23-instrument .vc-top .vc-resources{border-bottom:2px solid #d2b57a!important}
.vc-battle.vc-r23-instrument .vc-resource strong{font-weight:850;letter-spacing:.015em}
.vc-battle.vc-r23-instrument .vc-resource small{font:700 10px/1 "Noto Serif HK",Georgia,serif;color:#d4c6a5}
.vc-battle.vc-r23-instrument .vc-phase{border-bottom:2px solid #d2b57a!important}
.vc-battle.vc-r23-instrument .vc-inspector .vc-detail{color:#e6dcc3}
.vc-battle.vc-r23-instrument .vc-inspector .vc-inspect-fact{
 border:0;border-radius:0;background:none;color:#d4dac5;
 border-bottom:1px solid #c5ab6c44;
}
.vc-battle.vc-r23-instrument .vc-inspector .vc-fact-hp{color:#ccecb1}
.vc-battle.vc-r23-instrument .vc-inspector .vc-fact-cargo{color:#efd294}
.vc-battle.vc-r23-instrument .vc-inspector .vc-fact-mode{color:#a8d4ea}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument .vc-cmd,
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument .vc-native-deck-toggle{
 border-radius:0!important;border:1px solid #b29a69!important;
 background:radial-gradient(ellipse at 50% 13%,#635d48,#343b32 54%,#202721 85%)!important;
 box-shadow:inset 0 0 0 1px #171914,inset 0 0 0 2px #a3875144,0 2px 3px #0008!important;
}
.vc-battle.vc-r23-instrument .vc-cmd .vc-label{font-weight:800;color:#ffe9bd}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument .vc-cmd[data-funding-r8=short]{
 background:radial-gradient(ellipse at 50% 13%,#70543b,#422e29 54%,#271d19 85%)!important;border-color:#ce8e73!important;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument .vc-cmd[data-funding-r8=funded]{border-top:2px solid #beda93!important}
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument .vc-cmd[aria-pressed=true],
.vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument .vc-native-deck-toggle[data-actual-action=deck_close]{
 background:linear-gradient(145deg,#93805b,#51412c 66%,#30281d)!important;border-color:#f2d88d!important;box-shadow:inset 0 2px #f4d7987a!important;
}
.vc-battle.vc-r23-instrument .vc-cmd:active{filter:brightness(1.2)}
.vc-battle.vc-r23-instrument .vc-deck[data-r23-command-state=target]{border-color:#e2c184!important}
.vc-battle.vc-r23-instrument .vc-field-action-rail>.vc-field-rail-caption,
.vc-battle.vc-r23-instrument .vc-deck-caption{font-weight:800;color:#efd6a2;border-bottom:1px solid #9f84533e;padding:2px 1px;letter-spacing:.035em}
.vc-battle.vc-r23-instrument .vc-message{background:linear-gradient(90deg,transparent,#171b19dd 12%,#171b19dd 88%,transparent)!important;border:0!important;box-shadow:none!important;border-radius:0!important;color:#fff0d0}
@media(orientation:landscape) and (min-width:761px){
 .vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument:not(.vc-no-commands) .vc-bottom[data-r23-instrument]:not([data-r23-instrument=none]){
   background:linear-gradient(180deg,#b99c65 0px,#615135 2px,#242824 3px,#171d1bf6 100%);
   box-shadow:0 4px 9px #000a;gap:1px;padding:2px;align-items:end;
 }
 .vc-battle.vc-r23-instrument .vc-bottom[data-r23-instrument]:not([data-r23-instrument=none]) .vc-deck{width:100%;max-width:none;justify-self:stretch}
}
@media(orientation:landscape) and (max-width:760px){
 .vc-battle.vc-command-r2.vc-premium-current.vc-citadel-r22.vc-r23-instrument .vc-r23-map-inscription{font-size:9px;line-height:10px}
}
@media(orientation:portrait){
 .vc-battle.vc-r23-instrument .vc-bottom{gap:2px}
}
'''
def transform_console(s):
    s=once(s,'import {mountCitadelHUD} from "./compatibility-citadel-hud-r22.mjs";','import {mountCitadelHUD} from "./compatibility-citadel-hud-r22.mjs";\nimport {mountBattleInstrument} from "./compatibility-field-instrument-r23.mjs";')
    s=once(s,'const deckToggle=button("","vc-native-deck-toggle");','const instrument=mountBattleInstrument(host,bottom,deck,mapbox);\n const deckToggle=button("","vc-native-deck-toggle");')
    s=once(s,'buttons();campaign.sync();intelligence.sync();','buttons();instrument.sync(s,renderReady());campaign.sync();intelligence.sync();')
    s=once(s,'mapCoverage.textContent="未核實原生地圖座標，暫停地圖顯示";','instrument.coverage(null);mapCoverage.textContent="未核實原生地圖座標，暫停地圖顯示";')
    s=once(s,'const q=paintNativeMapTerrain(s,mm);mapCoverage.textContent=','const q=paintNativeMapTerrain(s,mm);instrument.coverage(q.percentKnown);mapCoverage.textContent=')
    s=once(s,'citadel.dispose();','citadel.dispose();instrument.dispose();')
    return s
def transform_html(s):
    return once(s,'<link rel="stylesheet" href="runtime/compatibility-group-touch-r17.css">','<link rel="stylesheet" href="runtime/compatibility-group-touch-r17.css">\n<link rel="stylesheet" href="runtime/compatibility-field-instrument-r23.css">')
def overlay(p):
    return {'runtime/compatibility-field-instrument-r23.mjs':MODULE.encode(),'runtime/compatibility-field-instrument-r23.css':CSS.encode()}
