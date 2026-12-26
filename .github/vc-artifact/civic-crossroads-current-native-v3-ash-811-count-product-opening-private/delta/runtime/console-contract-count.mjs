import {cellIndex as actualIndex,physicalCenter,uniqueCell,minimapTransform} from './actual-topology.mjs';
/** Pure presentation helpers; no game model, economy, pathfinding or save. */
export function project(v,p){
 const d=p.map((n,i)=>n-v.position[i]),dot=a=>a.reduce((n,b,i)=>n+b*d[i],0),[x,y,w,h]=v.logical_rect;
 const H=v.keep_aspect===1?v.orthographic_size:v.orthographic_size*h/w,W=H*w/h;
 return [x+w*(.5+dot(v.basis[0])/W),y+h*(.5-dot(v.basis[1])/H)];
}
export function logical(v,r,x,y){
 const [a,b,w,h]=v.logical_rect;
 if(!(r.width>0&&r.height>0))throw Error("Invalid canvas geometry");
 return [a+Math.max(0,Math.min(1-1e-7,(x-r.left)/r.width))*w,b+Math.max(0,Math.min(1-1e-7,(y-r.top)/r.height))*h];
}
export function cellIndex(t,c){return actualIndex(t,...c);}
export function current(t,c){const i=cellIndex(t,c);return i>=0&&!!t.current[i]&&!!t.explored[i]&&[1,2,3].includes(t.known[i]);}
export function minimapRows(s){
 const rows=[];
 for(const [kind,list] of [["keep",s.keeps],["site",s.sites],["stock",s.stocks],["flag",s.flags],["actor",s.actors]]){
  for(const a of list)if(current(s.terrain,a.cell)&&!(kind==="keep"&&!a.alive)&&!(kind==="stock"&&a.left<=0))rows.push({kind,id:a.id,cell:a.cell,team:Number.isInteger(a.team)?a.team:null,own:kind==="actor"?a.seat===s.seat:kind==="keep"?a.id===s.seat:a.owner===s.seat});
 }
 return rows;
}
export function ground(v,q){
 const [x,y,w,h]=v.logical_rect,H=v.keep_aspect===1?v.orthographic_size:v.orthographic_size*h/w,W=H*w/h;
 const u=((q[0]-x)/w-.5)*W,b=(.5-(q[1]-y)/h)*H;
 const p=v.position.map((n,i)=>n+u*v.basis[0][i]+b*v.basis[1][i]);
 const z=v.basis[2];if(Math.abs(z[1])<1e-6)return null;
 return p.map((n,i)=>n-z[i]*p[1]/z[1]);
}
export function boundedMinimapPan(v,t,cell){
 const [x,z]=physicalCenter(t,...cell),d=project(v,[x,0,z]),f=project(v,[v.focus[0],0,v.focus[2]]);
 const p=d.map((n,i)=>n-f[i]);const [, ,w,h]=v.logical_rect;
 const scale=Math.min(1,.94*w/Math.max(1,Math.abs(p[0])),.94*h/Math.max(1,Math.abs(p[1])));
 return p.map(n=>n*scale);
}
export function pickCommands(s){return s.active&&s.input_allowed?s.hud.commands.filter(c=>c.label?.trim()).slice().sort((a,b)=>a.rect[1]-b.rect[1]||a.rect[0]-b.rect[0]||a.token.localeCompare(b.token)):[];}
export function ownsCommand(s,session,token){return !!s?.active&&s.input_allowed&&s.session===session&&s.hud.commands.some(c=>c.token===token);}

// Exact new hex path. Square legacy mapping unchanged by caller.
export function createHexMinimap(t,size){
 if(!t.hex||!Number.isSafeInteger(size)||size<=0||size>512)throw Error('exact bounded hex minimap');
 const transform=minimapTransform(t,size,size),data=new Uint8ClampedArray(size*size*4);
 const dark=[16,24,22],colors=[[57,76,53],[55,99,118],[123,116,88]],memory=[[33,46,32],[32,54,66],[64,59,47]];
 for(let y=0;y<size;y++)for(let x=0;x<size;x++){
  const q=transform.pixelToCell(x+.5,y+.5),i=q?cellIndex(t,q):-1,j=(y*size+x)*4;let rgb=dark;
  if(i>=0&&t.explored[i]&&[1,2,3].includes(t.known[i]))rgb=(t.current[i]?colors:memory)[t.known[i]-1];
  data[j]=rgb[0];data[j+1]=rgb[1];data[j+2]=rgb[2];data[j+3]=255;
 }
 return {data,worldToPixel:transform.worldToPixel,cellToPixel:c=>transform.worldToPixel(...physicalCenter(t,...c)),pixelToCell:(x,y)=>transform.pixelToCell(x,y)};
}
