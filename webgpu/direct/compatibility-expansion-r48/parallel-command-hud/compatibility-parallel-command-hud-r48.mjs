/** Private 6P HUD: display only exact validated local native snapshot data. */
import {domain,cellIndex,uniqueCell,physicalCenter,minimapTransform} from './actual-topology.mjs';
import {SIX_PROFILE,SIX_GEOMETRY,SIX_MODEL,current} from './compatibility-parallel-authority-r46.mjs';
const I=Number.isSafeInteger,F=Number.isFinite,W=192,H=166;
const rect=r=>Array.isArray(r)&&r.length===4&&r.every(F)&&r[2]>0&&r[3]>0;
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const safeString=(s,n)=>typeof s==='string'&&s.length>0&&s.length<=n;
const TOK=/^button:\d{1,24}(?::(?:grand|presentation):[a-f0-9]{64})?$/;
const methods=new Set(['command','set_deck_category','grand_slot','presentation_control']);
const denyActions=new Set(['open_match_menu','close_match_menu','home','two','four','six','rematch','debrief_title','grand_toggle','grand_forestry_toggle','grand_noop','grand_charter_done','grand_charter_wait','grand_market_wait']);
export function parseHudRows(raw){
 const h=raw?.hud,v=raw?.view?.logical_rect;
 if(!h||h.lifecycle_state!=='battle'||!rect(v)||!Array.isArray(h.commands)||h.commands.length>128)return null;
 const seen=new Set(),rows=[];
 for(const x of h.commands){
  if(!x||typeof x.token!=='string'||!TOK.test(x.token)||seen.has(x.token)||!methods.has(x.method)||!safeString(x.action,100)||denyActions.has(x.action)||!safeString(x.label,256)||!rect(x.rect))return null;
  const [a,b,c,d]=x.rect;
  if(a<v[0]||b<v[1]||a+c>v[0]+v[2]+1e-6||b+d>v[1]+v[3]+1e-6)return null;
  let cost=null;
  if(x.display_cost!=null){if(!Array.isArray(x.display_cost)||x.display_cost.length!==3||!x.display_cost.every(i=>I(i)&&i>=0))return null;cost=x.display_cost.slice();}
  seen.add(x.token);rows.push({token:x.token,action:x.action,method:x.method,label:x.label,rect:x.rect.slice(),cost});
 }
 return {rows,status:typeof h.status==='string'?h.status.slice(0,240):'',age:I(h.age)&&h.age>=1&&h.age<=12?h.age:null};
}
export function sameCommand(a,b){return !!a&&!!b&&equal([a.token,a.action,a.method,a.label,a.rect,a.cost],[b.token,b.action,b.method,b.label,b.rect,b.cost]);}
export function exactHudScope(a){
 return !!a?.active&&a.proof?.profile===SIX_PROFILE&&a.proof?.geometry===SIX_GEOMETRY&&a.proof?.model===SIX_MODEL&&a.proof?.saveMode==='fresh_only_codec_unqualified'&&a.proof?.currentOnlyEntities===true&&a.proof?.nativeMutation===false&&a.proof?.actualMapCount===6&&a.terrain?.hex===true&&a.terrain?.width===337&&a.terrain?.radius===168&&a.terrain?.current?.length===337*337&&a.terrain?.explored?.length===337*337&&a.terrain?.known?.length===337*337;
}
const palette={unknown:[15,22,20,255],outside:[12,17,16,255],current:[[0,0,0,255],[102,127,70,255],[63,121,136,255],[162,141,109,255]],known:[[0,0,0,255],[56,71,47,255],[35,65,75,255],[79,72,58,255]]};
export function rasterIndex(t,width=W,height=H){
 const tr=minimapTransform(t,width,height),indices=new Int32Array(width*height);indices.fill(-1);
 for(let y=0;y<height;y++)for(let x=0;x<width;x++){
  const c=tr.pixelToCell(x+.5,y+.5);
  if(c&&domain(t,...c))indices[y*width+x]=cellIndex(t,...c);
 }
 return {indices,tr,width,height};
}
export function rasterColors(t,map,out){
 const d=out??new Uint8ClampedArray(map.indices.length*4);
 for(let j=0;j<map.indices.length;j++){
  const i=map.indices[j],code=i>=0?t.known[i]:255;
  const color=i<0||code===255?palette.outside:!t.explored[i]||![1,2,3].includes(code)?palette.unknown:(t.current[i]?palette.current:palette.known)[code];
  d.set(color,j*4);
 }
 return d;
}
// A ground focus polygon is camera evidence, NOT explored or current fog.
export function mapPolygon(v,ground,tr){
 const [x,y,w,h]=v.logical_rect,q=[[x,y],[x+w,y],[x+w,y+h],[x,y+h]].map(p=>ground(v,p));
 if(q.some(p=>!p||!p.every(F)))return null;
 return q.map(p=>tr.worldToPixel(p[0],p[2]));
}
export function visibleMarkers(a){
 const out=[];
 if(!exactHudScope(a))return out;
 for(const kind of ['keeps','sites','stocks','flags','actors'])for(const r of a.rows[kind]){
  if(!current(a.terrain,r.cell)||!r.world.every(F)||kind==='keeps'&&!r.alive)continue;
  const c=uniqueCell(a.terrain,r.world[0],r.world[2]);if(!c||!current(a.terrain,c))continue;
  const id=kind.replace(/s$/,'')+':'+r.id;
  out.push({id,kind,world:r.world.slice(),team:r.team??r.owner_team??null,own:kind==='actors'?r.seat===0:kind==='keeps'?r.id===0:r.owner===0,selected:kind==='actors'&&r.selected===true,material:kind==='stocks'?r.kind:null});
 }
 return out;
}
// Native pan_pixels(delta) equals ground_on_screen(center+delta)-ground_on_screen(center).
// At zoom=1 and same exact camera, project(target)-project(focus) gives the
// required signed native delta. Clamp uniformly to ONE native request range.
export function mapIntent(a,pos,project){
 if(!exactHudScope(a)||!Array.isArray(pos)||pos.length!==2||!pos.every(F))return null;
 const c=uniqueCell(a.terrain,...pos);if(!c)return null;const i=cellIndex(a.terrain,...c);
 if(!a.terrain.explored[i]||![1,2,3].includes(a.terrain.known[i]))return null;
 const target=physicalCenter(a.terrain,...c),v=a.view,focus=v.focus;
 const p=project(v,[target[0],0,target[1]]),q=project(v,[focus[0],0,focus[2]]),delta=[p[0]-q[0],p[1]-q[1]];
 if(!delta.every(F)||Math.hypot(...delta)<1)return null;
 const [,,w,h]=v.logical_rect,ratio=Math.min(1,w/Math.max(Math.abs(delta[0]),1),h/Math.max(Math.abs(delta[1]),1));
 return {type:'camera',pan:delta.map((n,i)=>Math.max(-[w,h][i],Math.min([w,h][i],n*ratio))),zoom:1,expected:{kind:'map-pan',cell:c,oneBoundedStep:true,fullDelta:ratio===1}};
}
const styles={
 shell:{position:'absolute',inset:'0',pointerEvents:'none',font:'600 12px system-ui,-apple-system,sans-serif',color:'#e8ddc1',zIndex:'3'},
 top:{position:'absolute',left:'max(7px, env(safe-area-inset-left))',top:'max(7px, env(safe-area-inset-top))',display:'flex',gap:'3px',alignItems:'center',padding:'5px',background:'#182720ed',border:'1px solid #b59a62',boxShadow:'0 2px 12px #080b0a99',borderRadius:'4px'},
 bank:{borderRight:'1px solid #6b6047',padding:'1px 5px',whiteSpace:'nowrap',fontVariantNumeric:'tabular-nums'},
 map:{position:'absolute',left:'max(7px, env(safe-area-inset-left))',bottom:'max(8px, env(safe-area-inset-bottom))',width:'clamp(96px, 25vw, 168px)',padding:'4px',border:'1px solid #b59a62',background:'#182720ed',boxShadow:'0 3px 12px #080b0a88',pointerEvents:'auto'},
 deck:{position:'absolute',right:'max(7px, env(safe-area-inset-right))',bottom:'max(63px, calc(env(safe-area-inset-bottom) + 63px))',maxWidth:'calc(75% - 18px)',width:'min(55vw, 430px)',padding:'5px',background:'#182720ed',border:'1px solid #b59a62',boxShadow:'0 3px 12px #080b0a88',pointerEvents:'auto'},
 grid:{display:'flex',gap:'3px',overflowX:'auto',overscrollBehavior:'contain',touchAction:'pan-x'},
 button:{minHeight:'44px',minWidth:'56px',flex:'0 0 auto',border:'1px solid #927546',borderRadius:'3px',background:'#33483a',color:'#ebd49a',font:'600 11px system-ui',padding:'4px',whiteSpace:'normal',touchAction:'manipulation'},
 beep:{font:'11px system-ui',lineHeight:'1.25',minHeight:'15px',whiteSpace:'normal',overflow:'hidden'},
};
const bankIcons=['☘','▥','◆'];
const glyph=s=>/^(deck_next|deck_open)$/.test(s)?'›':/^(deck_prev|deck_close)$/.test(s)?'‹':/food|berry|farm/i.test(s)?'☘':/wood|lumber|forest/i.test(s)?'▥':/iron|mine/i.test(s)?'◆':/build|house|barracks|wall|stable/i.test(s)?'⌂':/train|spear|bow|horse|unit/i.test(s)?'♟':'◈';
export function mountParallelHud(doc,arena,onIntent,ground,project){
 const make=(tag,skin,text='')=>{const el=doc.createElement(tag);Object.assign(el.style,skin);if(text)el.textContent=text;return el;};
 const shell=make('section',styles.shell);shell.hidden=true;shell.setAttribute('aria-label','原生資料戰術介面');
 const top=make('div',styles.top),bank=bankIcons.map((x,i)=>{const b=make('span',styles.bank);b.setAttribute('aria-label',['糧食','木材','鐵礦'][i]);top.append(b);return b;});
 const age=make('span',{padding:'0 4px'}),picked=make('span',{padding:'0 4px'});top.append(age,picked);
 const mapPanel=make('div',styles.map),label=make('div',{font:'bold 11px system-ui',letterSpacing:'.04em'},'戰術圖 · 已探索'),canvas=make('canvas',{display:'block',width:'100%',height:'auto',touchAction:'manipulation',aspectRatio:W+'/'+H});
 canvas.width=W;canvas.height=H;canvas.setAttribute('aria-label','點擊已探索地點以移動鏡頭（一次原生指令）');
 const zoom=make('div',{display:'flex',gap:'4px'}),zi=make('button',{...styles.button,minHeight:'44px',minWidth:'44px',flex:'1'},'＋'),zo=make('button',{...styles.button,minHeight:'44px',minWidth:'44px',flex:'1'},'−');zi.type=zo.type='button';zi.setAttribute('aria-label','縮近鏡頭');zo.setAttribute('aria-label','拉遠鏡頭');zoom.append(zi,zo);mapPanel.append(label,canvas,zoom);
 const deck=make('div',styles.deck),title=make('div',{font:'bold 12px system-ui',marginBottom:'4px'}),grid=make('div',styles.grid),result=make('div',styles.beep),native=make('div',{...styles.beep,color:'#b6baa4'});deck.append(title,grid,result,native);
 shell.append(top,mapPanel,deck);arena.append(shell);
 const ctx=canvas.getContext('2d'),bg=doc.createElement('canvas');bg.width=W;bg.height=H;const bgctx=bg.getContext('2d');let map=null,session=null,lastTerrain=null,lastStamp=null,deckKey=null,rows=[],a=null,enabled=false,cards=[];
 function clear(){shell.hidden=true;enabled=false;a=null;lastStamp=null;lastTerrain=null;deckKey=null;session=null;map=null;rows=[];cards=[];grid.replaceChildren();result.textContent='';native.textContent='';ctx?.clearRect(0,0,W,H);}
 function send(e,intent){if(!enabled||!e.isTrusted)return;onIntent(e,intent);}
 canvas.addEventListener('click',e=>{if(!map||!a||!enabled||!e.isTrusted)return;const r=canvas.getBoundingClientRect();if(!(r.width>0&&r.height>0))return;const p=map.tr.pixelToWorld((e.clientX-r.left)*W/r.width,(e.clientY-r.top)*H/r.height);send(e,{kind:'map',world:p});});
 zi.addEventListener('click',e=>send(e,{kind:'zoom',zoom:.8}));zo.addEventListener('click',e=>send(e,{kind:'zoom',zoom:1.25}));
 function draw(aa){
  if(!ctx||!bgctx)return;
  if(session!==aa.session||!map){session=aa.session;map=rasterIndex(aa.terrain);lastTerrain=null;}
  if(lastTerrain!==aa.terrain){const img=bgctx.createImageData(W,H);rasterColors(aa.terrain,map,img.data);bgctx.putImageData(img,0,0);lastTerrain=aa.terrain;}
  ctx.clearRect(0,0,W,H);ctx.drawImage(bg,0,0);
  for(const r of visibleMarkers(aa)){
   const [x,y]=map.tr.worldToPixel(r.world[0],r.world[2]);ctx.fillStyle=r.kind==='stocks'?['#d5c076','#87b574','#b5b9ca'][r.material]:r.team===1?'#dc805b':r.own?'#81c8e2':r.team===0?'#c0c6be':'#ceb175';
   if(r.kind==='keeps'||r.kind==='sites'){const d=r.kind==='keeps'?5:3;ctx.fillRect(x-d*.5,y-d*.5,d,d);}else {ctx.beginPath();ctx.arc(x,y,r.selected?2.4:r.kind==='actors'?1.25:1.6,0,2*Math.PI);ctx.fill();}
  }
  const poly=mapPolygon(aa.view,ground,map.tr);if(poly){ctx.beginPath();ctx.moveTo(...poly[0]);for(const p of poly.slice(1))ctx.lineTo(...p);ctx.closePath();ctx.strokeStyle='#faf1c5';ctx.lineWidth=1.2;ctx.stroke();}
 }
 function update(aa,surface,g,reply){
  if(!exactHudScope(aa)||!surface||!surface.hud){clear();return;}
  shell.hidden=false;a=aa;enabled=g?.ready===true&&g?.pending!==true;
  const stamp=aa.session+':'+aa.sequence;
  if(lastStamp!==stamp){
   bank.forEach((b,i)=>b.textContent=bankIcons[i]+' '+aa.native.bank[i]);age.textContent=surface.hud.age===null?'':'時代 '+surface.hud.age;picked.textContent='選取 '+aa.native.selected.length;
   native.textContent=surface.hud.status;
   rows=surface.hud.rows;
   const k=JSON.stringify(rows);
   if(k!==deckKey){deckKey=k;cards=[];grid.replaceChildren();
    for(const r of rows){const b=make('button',styles.button);b.type='button';b.dataset.nativeToken=r.token;const icon=make('span',{display:'block',font:'bold 16px system-ui'},glyph(r.action)),text=make('span',{display:'block',maxWidth:'96px'},r.label);b.append(icon,text);
     if(r.cost){const cost=make('span',{display:'block',color:'#d4be82'},r.cost.map((n,i)=>n?bankIcons[i]+' '+n:'').filter(Boolean).join(' '));b.append(cost);}
     b.addEventListener('click',e=>send(e,{kind:'command',row:r}));cards.push(b);grid.append(b);}
   }
   draw(aa);lastStamp=stamp;
  }
  title.textContent=rows.length?'原生指令 · '+rows.length:'原生指令 · 未開放';
  for(const b of cards){b.disabled=!enabled;b.style.opacity=enabled?'1':'.55';}zi.disabled=zo.disabled=!enabled;zi.style.opacity=zo.style.opacity=enabled?'1':'.55';canvas.setAttribute('aria-disabled',String(!enabled));
  if(surface.pending||surface.rally)result.textContent='原生選址模式，請返回原生戰局完成。';
  else if(g?.pending)result.textContent='等待原生確認…';
  else if(reply&&reply.session===aa.session)result.textContent=reply.accepted?(reply.expected?.kind==='map-pan'&&!reply.expected.fullDelta?'原生已接收 · 遠距只送一步平移':'原生已接收 · 結果以戰局為準'):'原生拒絕 · '+reply.reason.slice(0,48);
  else result.textContent=enabled?'點擊指令或戰術圖':'啟用觸控並同步後使用';
 }
 return {element:shell,update,clear};
}
