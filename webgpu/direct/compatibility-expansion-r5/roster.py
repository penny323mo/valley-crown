"""R5 actual current-native battlefield roster glyphs; presentational only."""
MODULE='runtime/compatibility-field-roster-r5.mjs'
JS=r'''/** One noninteractive CSS-pixel canvas over the real battlefield.
 * Exact currently admitted native/renderer rows only; no gameplay commands,
 * simulated state, unknown actors, max HP, hidden enemy HP or hidden modes. */
import {project,current} from './console-contract.mjs';
const roles=Object.freeze({worker:'worker',spear:'spear',bow:'bow',horse:'horse',armour:'shield',armor:'shield',guardian:'shield',ram:'ram'});
const colors=Object.freeze({own:'#a9f0eb',ally:'#bad6a4',enemy:'#ffad91',selected:'#ffe2a1',neutral:'#d4c4a6'});
const finiteRow=a=>Number.isSafeInteger(a?.id)&&Array.isArray(a.cell)&&a.cell.length===2&&a.cell.every(Number.isSafeInteger)&&Array.isArray(a.world)&&a.world.length===3&&a.world.every(Number.isFinite)&&Object.hasOwn(roles,a.kind)&&Number.isSafeInteger(a.seat)&&Number.isSafeInteger(a.team);
const samePosition=(a,b)=>Array.isArray(b)&&b.length===3&&a.every((x,i)=>Number.isFinite(b[i])&&Math.abs(x-b[i])<=1e-4);
export function actualFieldRoster(s,r){
 if(!s?.active||s.hud?.lifecycle_state!=='battle'||!Array.isArray(s.actors)||!Array.isArray(s.hud.selected)||s.terrain?.hex||r?.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||r.session!==s.session||r.sequence!==s.sequence||r.missing?.length!==0||!Array.isArray(r.actors)||!Array.isArray(s.view?.logical_rect))return [];
 const teams=new Set(s.actors.filter(a=>finiteRow(a)&&a.seat===s.seat).map(a=>a.team));
 for(const k of s.keeps??[])if(k.id===s.seat&&Number.isSafeInteger(k.team))teams.add(k.team);
 const ownTeam=teams.size===1?[...teams][0]:null;
 const rendered=new Map(),duplicates=new Set();for(const a of r.actors){if(rendered.has(a.id))duplicates.add(a.id);rendered.set(a.id,a);}
 const nativeSeen=new Set(),seenTwice=new Set();for(const a of s.actors){if(nativeSeen.has(a.id))seenTwice.add(a.id);nativeSeen.add(a.id);}
 const selected=new Set(s.hud.selected),out=[];
 for(const a of s.actors){if(!finiteRow(a)||seenTwice.has(a.id)||duplicates.has(a.id)||!current(s.terrain,a.cell))continue;
  const draw=rendered.get(a.id);if(!draw||draw.kind!==a.kind||draw.team!==a.team||!samePosition(a.world,draw.position))continue;
  const own=a.seat===s.seat,picked=own&&a.selected===true&&selected.has(a.id);
  if(a.kind==='worker'&&!picked)continue; // Don't flood the map with village-worker emblems.
  const relation=own?'own':ownTeam===null?'neutral':a.team===ownTeam?'ally':'enemy';
  const point=project(s.view,a.world);if(!point.every(Number.isFinite))continue;
  const hp=picked&&Number.isFinite(a.hp)&&a.hp>=0?a.hp:null;
  out.push({id:a.id,kind:a.kind,glyph:roles[a.kind],relation,picked,hp,point});
 }
 return out.sort((a,b)=>Number(b.picked)-Number(a.picked)||Number(a.relation==='enemy')-Number(b.relation==='enemy')||a.id-b.id);
}
const hit=(a,b)=>a.x<b.x+b.w&&a.x+a.w>b.x&&a.y<b.y+b.h&&a.y+a.h>b.y;
const within=(x,y,w,h,bw,bh)=>x>=3&&y>=3&&x+w<=bw-3&&y+h<=bh-3;
function insignia(ctx,kind,x,y){ctx.save();ctx.translate(x,y);ctx.lineWidth=1.45;ctx.lineCap='round';ctx.lineJoin='round';ctx.beginPath();
 switch(kind){
 case 'worker':ctx.moveTo(-4,3);ctx.lineTo(2,-4);ctx.moveTo(-2,-2);ctx.lineTo(4,-2);ctx.lineTo(5,1);break;
 case 'spear':ctx.moveTo(-4,4);ctx.lineTo(3,-4);ctx.lineTo(5,-5);ctx.lineTo(4,-1);ctx.lineTo(3,-4);break;
 case 'bow':ctx.moveTo(-3,-5);ctx.quadraticCurveTo(6,0,-3,5);ctx.lineTo(-3,-5);ctx.moveTo(-5,0);ctx.lineTo(5,0);break;
 case 'horse':ctx.moveTo(-4,4);ctx.lineTo(-3,-1);ctx.lineTo(1,-5);ctx.lineTo(1,-2);ctx.lineTo(4,1);ctx.lineTo(1,2);ctx.lineTo(-1,1);ctx.lineTo(-1,4);break;
 case 'shield':ctx.moveTo(-4,-4);ctx.lineTo(4,-4);ctx.lineTo(4,0);ctx.lineTo(0,5);ctx.lineTo(-4,0);ctx.closePath();ctx.moveTo(0,-3);ctx.lineTo(0,3);break;
 case 'ram':ctx.moveTo(-4,4);ctx.lineTo(-4,-1);ctx.lineTo(0,-4);ctx.lineTo(4,-1);ctx.lineTo(4,4);ctx.moveTo(-5,1);ctx.lineTo(5,1);break;
 }ctx.stroke();ctx.restore();}
function glyphFrame(ctx,row,b,ax,ay,px){const col=row.picked?colors.selected:colors[row.relation];
 // Engraved banner-shaped crest. A selected one carries exact observed life,
 // never an assumed percentage/reconstructed maximum.
 const g=15;ctx.strokeStyle='#0e1514dd';ctx.lineWidth=2.5;ctx.beginPath();ctx.moveTo(ax,ay-3);ctx.lineTo(Math.max(b.x+3,Math.min(ax,b.x+b.w-3)),b.y+b.h-1);ctx.stroke();
 ctx.strokeStyle=col;ctx.lineWidth=.85;ctx.beginPath();ctx.moveTo(ax,ay-3);ctx.lineTo(Math.max(b.x+3,Math.min(ax,b.x+b.w-3)),b.y+b.h-1);ctx.stroke();
 const {x,y,w,h}=b;ctx.fillStyle=row.picked?'#152e2bea':'#15221fdf';ctx.strokeStyle=col;ctx.lineWidth=row.picked?1.5:1;
 ctx.beginPath();ctx.moveTo(x+2,y);ctx.lineTo(x+w-2,y);ctx.lineTo(x+w,y+2);ctx.lineTo(x+w,y+h-4);ctx.lineTo(x+w*.5,y+h);ctx.lineTo(x,y+h-4);ctx.lineTo(x,y+2);ctx.closePath();ctx.fill();ctx.stroke();
 ctx.strokeStyle=col;insignia(ctx,row.glyph,x+g/2,y+(h-2)/2);
 if(px!==null){ctx.fillStyle=col;ctx.textBaseline='middle';ctx.font='bold 10px system-ui,sans-serif';ctx.fillText(px,x+g+1,y+(h-2)/2);}
 if(row.picked){ctx.strokeStyle=col;ctx.lineWidth=1.4;ctx.beginPath();ctx.moveTo(ax-5,ay);ctx.lineTo(ax-5,ay+3);ctx.lineTo(ax+5,ay+3);ctx.lineTo(ax+5,ay);ctx.stroke();}
}
export function mountBattleRoster({host,canvas}){
 const layer=document.createElement('canvas');layer.className='vc-r5-field-roster';layer.setAttribute('aria-hidden','true');layer.style.cssText='position:absolute;inset:0;width:100%;height:100%;pointer-events:none;display:block;touch-action:none;';host.insertBefore(layer,canvas.nextSibling);
 const ctx=layer.getContext('2d',{alpha:true}); // independent overlay, never the native world WebGL canvas
 const hide=()=>{layer.hidden=true;layer.dataset.actualRosterCount='0';};hide();
 return {sync(s,r,ready){
  if(!ctx||!ready){hide();return;}
  const box=canvas.getBoundingClientRect();if(!box.width||!box.height){hide();return;}
  const rows=actualFieldRoster(s,r);if(!rows.length){hide();return;}
  const [ox,oy,lw,lh]=s.view.logical_rect;if(![ox,oy,lw,lh].every(Number.isFinite)||lw<=0||lh<=0){hide();return;}
  const ww=box.width,hh=box.height,dpr=Math.min(2,Math.max(1,window.devicePixelRatio||1));const cw=Math.round(ww*dpr),ch=Math.round(hh*dpr);
  if(layer.width!==cw||layer.height!==ch){layer.width=cw;layer.height=ch;}
  layer.hidden=false;ctx.setTransform(cw/ww,0,0,ch/hh,0,0);ctx.clearRect(0,0,ww,hh);
  const placed=[];let n=0,picked=0;const sx=ww/lw,sy=hh/lh;
  // Native reserved areas and actual HTML controls remain uncovered. They
  // also appear later in paint order; no overlay button or pointer target.
  const reserved=[...(s.hud.world_input_exclusions??[]),...(s.hud.commands??[]).map(q=>q.rect)].filter(a=>Array.isArray(a)&&a.length===4&&a.every(Number.isFinite)).map(([x,y,w,h])=>({x:(x-ox)*sx,y:(y-oy)*sy,w:w*sx,h:h*sy}));
  for(const row of rows){if(n>=80)break;const ax=(row.point[0]-ox)*sx,ay=(row.point[1]-oy)*sy;
   if(ax<3||ax>ww-3||ay<3||ay>hh-3)continue;
   if(reserved.some(b=>ax>=b.x&&ax<=b.x+b.w&&ay>=b.y&&ay<=b.y+b.h))continue;
   const px=row.hp===null?null:`♥ ${Number.isInteger(row.hp)?row.hp:'≈'+row.hp.toFixed(1)}`;
   ctx.font='bold 10px system-ui,sans-serif';const w=px===null?15:Math.min(78,18+ctx.measureText(px).width+3),h=14;
   // Badge center derives from the actual rendered ground position. Avoid
   // covering the actor itself, plus any earlier selected/military badge.
   // Adaptive UI offset only; not a replacement selection hit area.
   const base=Math.max(11,Math.min(24,hh/Math.max(10,s.view.orthographic_size)*.57));
   const slots=[[0,0],[0,-15],[-w-3,-4],[w+3,-4]];
   let b=null;for(const [dx,dy] of slots){const v={x:Math.round(ax-w/2+dx),y:Math.round(ay-base-h+dy),w,h};if(!within(v.x,v.y,w,h,ww,hh)||reserved.some(q=>hit(v,q))||placed.some(q=>hit(v,q)))continue;b=v;break;}
   if(!b)continue;
   glyphFrame(ctx,row,b,ax,ay,px);placed.push({x:b.x-2,y:b.y-1,w:b.w+4,h:b.h+2});n++;if(row.picked)picked++;
  }
  layer.dataset.actualRosterCount=String(n);layer.dataset.actualSelectedCount=String(picked);if(!n)hide();
 }};
}
'''

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R5 roster expected unique anchor: '+a[:100])
    return s.replace(a,b,1)
def transform_console(s):
    s='import {mountBattleRoster} from "./compatibility-field-roster-r5.mjs";\n'+s
    s=once(s,'host.append(canvas);','host.append(canvas);const roster=mountBattleRoster({host,canvas});')
    s=once(s,'host.hidden=false;host.classList.toggle("vc-partial-hold",','host.hidden=false;roster.sync(s,r,renderReady());host.classList.toggle("vc-partial-hold",')
    return s

def overlay(package):return {MODULE:JS.encode()}
