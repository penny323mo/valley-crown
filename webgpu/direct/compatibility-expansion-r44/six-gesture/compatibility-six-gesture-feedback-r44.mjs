/** Gesture-only DOM overlay. No world projection, camera prediction or input forwarding. */
const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const midpoint=(a,b)=>[(a[0]+b[0])/2,(a[1]+b[1])/2];
export function cueGeometry(rect,points,multi){
 if(!Array.isArray(rect)||rect.length!==4||!rect.every(Number.isFinite)||rect[2]<=0||rect[3]<=0||!Array.isArray(points))return null;
 const [x,y,w,h]=rect;
 const valid=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&p[0]>=x&&p[0]<x+w&&p[1]>=y&&p[1]<y+h;
 if(points.some(p=>!valid(p?.start)||!valid(p?.end)))return null;
 if(multi&&points.length===2){
  const [a,b]=points,end=[a.end,b.end],d0=distance(a.start,b.start),d1=distance(...end);
  const initial=midpoint(a.start,b.start),final=midpoint(...end);
  // Display only the *physical finger separation* as a relative percentage.
  // This does not predict the native camera's clamp, pose or accepted result.
  const label=d0>=16&&d1>=16&&Math.abs(d1-d0)>=6
    ?'雙指距離 '+Math.round(d1/d0*100)+'% · 放手生效'
    :distance(initial,final)>=6?'雙指平移 · 放手生效':'雙指移動／縮放 · 放手生效';
  return{type:'pair',rect:rect.slice(),end,label};
 }
 if(!multi&&points.length===1&&!points[0].up){
  const {start:a,end:b}=points[0],box=[Math.min(a[0],b[0]),Math.min(a[1],b[1]),Math.abs(a[0]-b[0]),Math.abs(a[1]-b[1])];
  if(box[2]>=8&&box[3]>=8)return{type:'box',rect:rect.slice(),box,label:'框選範圍 · 放手確認'};
 }
 return null;
}
const NS='http://www.w3.org/2000/svg';
const attr=(e,map)=>{for(const[k,v]of Object.entries(map))e.setAttribute(k,String(v))};
export function createGestureFeedback(doc){
 const element=doc.createElement('div');element.id='vc-r44-six-gesture-feedback';element.hidden=true;element.setAttribute('aria-hidden','true');
 Object.assign(element.style,{position:'absolute',inset:'0',pointerEvents:'none',overflow:'hidden'});
 const graphic=doc.createElementNS(NS,'svg');attr(graphic,{width:'100%',height:'100%','aria-hidden':'true','preserveAspectRatio':'none'});Object.assign(graphic.style,{position:'absolute',inset:'0',pointerEvents:'none'});
 const groupPair=doc.createElementNS(NS,'g'),line=doc.createElementNS(NS,'line'),rings=[0,1].map(()=>doc.createElementNS(NS,'circle')),box=doc.createElementNS(NS,'rect');
 attr(line,{stroke:'#ffe1a2','stroke-width':2,'stroke-dasharray':'6 5','vector-effect':'non-scaling-stroke'});
 for(const ring of rings)attr(ring,{r:13,stroke:'#ffe1a2','stroke-width':2,fill:'#18281a55','vector-effect':'non-scaling-stroke'});
 attr(box,{stroke:'#cde4a7','stroke-width':2,fill:'#92b77c26','vector-effect':'non-scaling-stroke'});
 groupPair.append(line,...rings);graphic.append(box,groupPair);element.append(graphic);
 const label=doc.createElement('span');Object.assign(label.style,{position:'absolute',left:'50%',bottom:'max(56px, calc(env(safe-area-inset-bottom) + 48px))',transform:'translateX(-50%)',background:'#14251edb',border:'1px solid #d9bd7c',borderRadius:'6px',color:'#ffdfa0',font:'bold 13px system-ui',padding:'6px 12px',whiteSpace:'nowrap',pointerEvents:'none'});element.append(label);
 let last=null;
 function clear(){if(last!==null){element.hidden=true;last=null;}}
 function show(value){
  if(!value){clear();return;}
  const key=JSON.stringify(value);if(key===last)return;
  attr(graphic,{viewBox:value.rect.join(' ')});
  if(value.type==='pair'){
   const [a,b]=value.end;attr(line,{x1:a[0],y1:a[1],x2:b[0],y2:b[1]});
   rings.forEach((r,i)=>attr(r,{cx:value.end[i][0],cy:value.end[i][1]}));attr(box,{display:'none'});attr(groupPair,{display:'inline'});
  }else if(value.type==='box'){
   const[x,y,width,height]=value.box;attr(box,{x,y,width,height,display:'inline'});attr(groupPair,{display:'none'});
  }else return clear();
  label.textContent=value.label;element.hidden=false;last=key;
 }
 return{element,show,clear};
}
