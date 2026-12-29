"""R26 native field command instrument. Integrates observed mixed-unit roles
into regiment plaques plus existing authoritative commands; no additional
request handlers or fabricated command/health/formation data."""
def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R26 command instrument anchor {s.count(a)} {a[:110]}')
    return s.replace(a,b,1)

JS=r'''// Display-only regiment activity derived from the existing current, visible,
// owned selectedRoleMuster rows. This is composition, not spatial formation.
const modes=Object.freeze([["idle","待命","待"],["move","行軍","行"],["attack","交戰","戰"],["work","工作","勤"],["other","其他","其"]]);
const n=v=>Number.isSafeInteger(v)&&v>=0;
export function regimentActivity(row){
 if(!row||!Number.isSafeInteger(row.count)||row.count<=0||!row.activity||Object.keys(row.activity).length!==modes.length||!modes.every(([k])=>n(row.activity[k]))||modes.reduce((sum,[k])=>sum+row.activity[k],0)!==row.count)return null;
 return modes.filter(([k])=>row.activity[k]>0).map(([mode,label,short])=>({mode,label,short,count:row.activity[mode],weight:row.activity[mode]/row.count}));
}
export function regimentPortraitKey(kind,rows){
 // Existing studio catalogue admits three team0 role portraits only.
 // A mixed team, missing team, unknown kind or missing row uses the symbol.
 if(!["worker","spear","bow"].includes(kind)||!Array.isArray(rows))return null;
 const matching=rows.filter(a=>a.kind===kind);
 return matching.length&&matching.every(a=>a.team===0)?kind+"-team0":null;
}
export function fillRegimentPlaque({item,role,label,rows,portraitProvider,svg,make}){
 const activity=regimentActivity(role);
 const portraitKey=regimentPortraitKey(role.key,rows);
 const symbol=({worker:"worker",spear:"spear",bow:"bow",horse:"horse",armor:"shield",armour:"shield",guardian:"shield",ram:"ram",siege_crew:"ram"})[role.key]??"command";
 const badge=make("span","vc-r26-regiment-emblem"),p=portraitKey?portraitProvider?.selectionElement?.(portraitKey):null;
 badge.append(p??svg(symbol));badge.setAttribute("aria-hidden","true");
 const info=make("span","vc-r26-regiment-info"),heading=make("span","vc-r26-regiment-title");
 heading.append(make("span","vc-r17-role-name",label),make("b",null,"×"+role.count));info.append(heading);
 if(activity){
  const strip=make("span","vc-r26-regiment-strip");strip.setAttribute("aria-hidden","true");
  const captions=make("span","vc-r19-chip-activity vc-r26-regiment-modes");
  for(const row of activity){
   const segment=make("i");segment.dataset.mode=row.mode;segment.style.flexGrow=String(row.count);strip.append(segment);
   const c=make("span",null,row.short+row.count);c.dataset.mode=row.mode;c.title=row.label+" "+row.count;captions.append(c);
  }
  info.append(strip,captions);
 }
 item.append(badge,info);
 item.setAttribute("data-r26-regiment",role.key);
}
'''
CSS=r'''
/* R26: command dais with regiment plaques, not a webpage/card pile.
 * Layout only changes existing HUD furniture, never the native action rows,
 * actual touch handlers, logical projection or native exclusion rectangles. */
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais {
 --vc26-ivory:#f0e1b7;--vc26-gilt:#c6a66b;--vc26-pale:#ecce8d;
 --vc26-wood:linear-gradient(180deg,#665545,#352d26 4px,#312920 9px,#1b211e 38%,#101917 100%);
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais:not(.vc-no-commands) .vc-bottom[data-r23-instrument]:is([data-r23-instrument="actor"],[data-r23-instrument="facility"],[data-r23-instrument="target"]){
 align-items:stretch;gap:2px;padding:3px;border:1px solid #957744;border-top:3px solid #ddc28a;
 background:var(--vc26-wood);box-shadow:inset 0 0 0 2px #271f18,0 -5px 14px #090f0ba0;
 clip-path:none;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-bottom[data-r23-instrument]:not([data-r23-instrument="none"]):not([data-r23-instrument="hold"]) .vc-inspector:not(.vc-empty-inspector),
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-bottom[data-r23-instrument]:not([data-r23-instrument="none"]):not([data-r23-instrument="hold"]) .vc-deck{
 border-color:#947544!important;box-shadow:inset 0 0 0 1px #131a17,inset 0 0 0 3px #b28c4a25!important;
 background:radial-gradient(ellipse at 50% 0%,#3e4b3b,#222d26 40%,#17211d 82%)!important;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-inspector[data-r24-plate]{
 min-height:0;max-height:min(195px,38dvh);align-self:stretch;padding:7px;gap:7px;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-inspector[data-r24-plate] .vc-inspect-text{
 overflow:auto;overscroll-behavior:contain;max-height:100%;align-content:start;touch-action:pan-y;scrollbar-width:thin;scrollbar-color:#977d4e #1a271f;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-inspector[data-r24-plate] h2{
 color:#d4b583;font:750 10px/1.2 "Songti TC","Noto Serif TC",Georgia,serif;letter-spacing:.045em;margin:0 0 1px;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-inspector[data-r24-plate] strong{
 font-size:clamp(13px,1.6vw,20px);font-weight:800;color:var(--vc26-ivory);text-shadow:0 1px #090d0a;
 border-bottom:1px solid #b69c6366;padding-bottom:4px;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-r24-stat{
 min-height:18px;gap:4px;padding:1px 2px;background:linear-gradient(90deg,#b5ba7515,transparent);border-bottom-color:#b1985845;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-r24-stat small{font-size:10px;line-height:1.1}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-r24-stat b{font-size:12px;font-variant-numeric:tabular-nums}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-r24-selection-plate{gap:1px;margin:1px 0}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-squad-register{
 display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:3px!important;max-height:none;overflow:visible;margin-top:2px;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-native-squad-r15 .vc-squad-register:not([hidden]){max-height:none;overflow:visible}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-native-squad-r15 .vc-squad-chip[data-r26-regiment]{
 display:grid;grid-template-columns:26px minmax(0,1fr);gap:3px!important;padding:3px!important;align-items:center;min-width:0;min-height:36px;
 border:1px solid #a88a58!important;border-radius:0!important;background:linear-gradient(135deg,#535742,#2d3a2e 47%,#202820)!important;
 box-shadow:inset 0 0 0 1px #151d18;white-space:normal;pointer-events:none;
}
.vc-battle.vc-r26-command-dais .vc-r26-regiment-emblem{
 width:26px;height:29px;display:grid;place-items:center;position:relative;overflow:hidden;isolation:isolate;
 background:radial-gradient(ellipse at 45% 25%,#7b6a49,#2b322a);border:1px solid #bfa16c;box-shadow:inset 0 0 0 1px #24291d;
 pointer-events:none;
}
.vc-battle.vc-r26-command-dais .vc-r26-regiment-emblem svg{width:20px!important;height:20px!important;stroke:#dfcca1!important;fill:none;stroke-width:1.55}
.vc-battle.vc-r26-command-dais .vc-r26-regiment-emblem>.vc-actual-selection-bust{
 position:absolute;max-width:none!important;max-height:none!important;width:266.6667%!important;height:266.6667%!important;object-fit:fill!important;
 left:var(--vc-bust-x)!important;top:var(--vc-bust-y)!important;filter:drop-shadow(0 1px 1px #10130b);
}
.vc-battle.vc-r26-command-dais .vc-r26-regiment-info{display:grid;gap:2px;min-width:0}
.vc-battle.vc-r26-command-dais .vc-r26-regiment-title{display:flex;align-items:baseline;gap:2px;justify-content:space-between;min-width:0}
.vc-battle.vc-r26-command-dais .vc-r26-regiment-title .vc-r17-role-name{font-size:10px;min-width:0;line-height:1.05;font-weight:750;color:#e6d8b3;overflow-wrap:anywhere}
.vc-battle.vc-r26-command-dais .vc-r26-regiment-title b{font-size:12px!important;color:#ffe6a7;line-height:1;flex:none}
.vc-battle.vc-r26-command-dais .vc-r26-regiment-strip{display:flex;gap:1px;height:3px;background:#131c16;width:100%;min-width:0}
.vc-battle.vc-r26-command-dais .vc-r26-regiment-strip i{flex-basis:0;min-width:0;background:var(--vc26-mode)}
.vc-battle.vc-r26-command-dais [data-mode="idle"]{--vc26-mode:#9ca69c}
.vc-battle.vc-r26-command-dais [data-mode="move"]{--vc26-mode:#abd8e5}
.vc-battle.vc-r26-command-dais [data-mode="attack"]{--vc26-mode:#ee936d}
.vc-battle.vc-r26-command-dais [data-mode="work"]{--vc26-mode:#e2c67d}
.vc-battle.vc-r26-command-dais [data-mode="other"]{--vc26-mode:#a4a0ba}
.vc-battle.vc-r26-command-dais .vc-r26-regiment-modes{display:flex;gap:2px 5px;flex-wrap:wrap;line-height:1.15!important;min-width:0}
.vc-battle.vc-r26-command-dais .vc-r26-regiment-modes>span{font-size:9px;font-weight:750;color:var(--vc26-mode);white-space:nowrap}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-r17-group-modes{white-space:normal;overflow:visible;text-overflow:clip;font-size:10px;line-height:1.2}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-deck .vc-native-action-card{
 border:1px solid #d4ba7a!important;border-radius:0!important;
 background:linear-gradient(145deg,#aa986025,transparent 35%),radial-gradient(ellipse at 50% 4%,#777257,#364839 56%,#202b23 100%)!important;
 box-shadow:inset 0 0 0 1px #161c17,inset 0 0 0 3px #a98b4933,0 2px 2px #121713!important;
 min-width:44px;min-height:44px;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-deck .vc-native-action-card>.vc-label{
 width:100%;background:linear-gradient(90deg,transparent,#131c18c0,transparent);border:0;text-shadow:0 1px #0b100c;
 color:#f2dfb0;font-weight:800;white-space:normal;overflow-wrap:anywhere;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-deck .vc-cmd[data-funding-r8="short"]{
 border-color:#bd815b!important;background:radial-gradient(ellipse at 50% 0%,#754f35,#473028 60%,#291e18)!important;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-deck .vc-cmd[data-funding-r8="funded"]{border-top:2px solid #c8d49b!important}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-deck .vc-cmd:active,
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-deck .vc-cmd[data-native-press="true"]{
 box-shadow:inset 0 2px 5px #000a,inset 0 0 0 2px #dcbf72!important;filter:brightness(1.25)
}
.vc-battle.vc-r26-command-dais .vc-r24-funding-readback{color:#f2e1b3;background:#18291d80;padding:3px 4px;border-top-color:#bc9c54}
@media(orientation:landscape) and (min-width:820px){
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-native-squad-r15:not(.vc-no-commands) .vc-bottom{
  grid-template-columns:clamp(82px,12vw,126px) minmax(208px,25vw) minmax(0,1fr);
 }
}
@media(orientation:landscape) and (max-width:819px){
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-native-squad-r15:not(.vc-no-commands) .vc-bottom{
  grid-template-columns:clamp(74px,12vw,98px) clamp(138px,23vw,188px) minmax(0,1fr)
 }
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-squad-register{
  grid-template-columns:repeat(auto-fit,minmax(105px,1fr))
 }
}
@media(orientation:landscape) and (max-height:440px){
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-inspector[data-r24-plate]{padding:4px;max-height:min(154px,39dvh)}
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-r24-stat{min-height:14px;padding:0}
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-r24-stat small{font-size:9px}
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-r24-stat b{font-size:11px}
}
@media(orientation:portrait){
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-bottom{grid-template-columns:clamp(74px,22vw,110px) minmax(0,1fr)}
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais .vc-inspector[data-r24-plate]{max-height:min(177px,27dvh)}
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-squad-register{grid-template-columns:repeat(auto-fit,minmax(100px,1fr))}
}
'''
def transform_html(s):
    return once(s,'<link rel="stylesheet" href="runtime/compatibility-war-table-r25.css">','<link rel="stylesheet" href="runtime/compatibility-war-table-r25.css">\n<link rel="stylesheet" href="runtime/compatibility-command-dais-r26.css">')
def transform_console(s):
    s=once(s,'import {mountSelectionPlate} from "./compatibility-selection-plate-r24.mjs";','import {mountSelectionPlate} from "./compatibility-selection-plate-r24.mjs";\nimport {fillRegimentPlaque} from "./compatibility-regiment-plaque-r26.mjs";')
    s=once(s,'const instrument=mountBattleInstrument(host,bottom,deck,mapbox);','const instrument=mountBattleInstrument(host,bottom,deck,mapbox);host.classList.add("vc-r26-command-dais");')
    s=once(s,'const short=r.activity.move?"行"+r.activity.move:r.activity.attack?"戰"+r.activity.attack:r.activity.work?"勤"+r.activity.work:r.activity.idle?"待"+r.activity.idle:"—";\n    item.append(svg(({worker:"worker",spear:"spear",bow:"bow",horse:"horse",armor:"shield",armour:"shield",guardian:"shield",ram:"ram",siege_crew:"ram"})[kind]??"command"),make("span","vc-r17-role-name",label),make("b",null,"×"+r.count),make("small","vc-r19-chip-activity",short));squad.append(item);','fillRegimentPlaque({item,role:r,label,rows:view.rows,portraitProvider:verifiedPortraits,svg,make});squad.append(item);')
    return s
def overlay(p):
    return {'runtime/compatibility-command-dais-r26.css':CSS.encode(),'runtime/compatibility-regiment-plaque-r26.mjs':JS.encode()}
