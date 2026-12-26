/** Candidate-only one-shot camera request planner. No scene camera override,
 * no fake authority, no new fog or gameplay footprint; caller measures actual
 * unobstructed CSS rect against DOM AND native HUD exclusions. */
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const finite=(n)=>Number.isFinite(n);
const vector=(v,n)=>Array.isArray(v)&&v.length===n&&v.every(finite);
export const KEEP_SCALE=1.24;
export const KEEP_MODEL=Object.freeze({width:5.2,depth:3.916,height:4.470,scale:KEEP_SCALE,source_sha:"8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f"});
export function keepCorners(world,yaw,scale=KEEP_SCALE){
 if(!vector(world,3)||!finite(yaw)||![1,KEEP_SCALE].includes(scale))throw Error("exact keep pose and opted geometry required");
 const c=Math.cos(yaw),s=Math.sin(yaw),out=[];
 for(const x of [-KEEP_MODEL.width/2,KEEP_MODEL.width/2])for(const z of [-KEEP_MODEL.depth/2,KEEP_MODEL.depth/2])for(const y of [0,KEEP_MODEL.height])out.push([world[0]+scale*(c*x+s*z),world[1]+scale*y,world[2]+scale*(-s*x+c*z)]);
 return out;
}
function bounds(p){return [Math.min(...p.map(q=>q[0])),Math.min(...p.map(q=>q[1])),Math.max(...p.map(q=>q[0])),Math.max(...p.map(q=>q[1]))];}
/** required targets must be the actual own keep + all own current opening actors
 * plus caller-selected exact current touchable resource anchors. Each target's
 * CSS padding is explicit, and a point may contain multiple actual geometry
 * corners. Do not pass inferred hidden or allied distant targets. */
export function project(v,world,css,size=v.orthographic_size,pan=[0,0]){
 const [,,lw,lh]=v.logical_rect,[cw,ch]=css,r=lw/lh,h=v.keep_aspect===1?size:size/r;
 const d=world.map((x,i)=>x-v.position[i]);return [cw*(.5+dot(v.basis[0],d)/(h*r))-pan[0]*cw/lw,ch*(.5-dot(v.basis[1],d)/h)-pan[1]*ch/lh];
}
export function planOpening({view:v,css,safeCssRect,targets,actualOpening,minimumSize=20,preferredSize=22}){
 if(actualOpening!==true||!vector(css,2)||!vector(safeCssRect,4)||!vector(v?.logical_rect,4)||!vector(v.position,3)||!v.basis?.every(q=>vector(q,3))||![0,1].includes(v.keep_aspect)||!finite(v.orthographic_size)||!Array.isArray(targets)||!targets.length)return {status:"HOLD_SCOPE_OR_MEASUREMENT"};
 const [cw,ch]=css,[x0,y0,x1,y1]=safeCssRect,[,,lw,lh]=v.logical_rect;
 if(cw<=0||ch<=0||x0<0||y0<0||x1>cw||y1>ch||x1<=x0||y1<=y0||Math.abs(cw/ch-lw/lh)>.035)return {status:"HOLD_ASPECT_OR_SAFE_RECT"};
 if(!targets.some(t=>t.type==="keep")||!targets.some(t=>t.type==="actor")||targets.some(t=>!t.current||!Array.isArray(t.points)||!t.points.length||!t.points.every(q=>vector(q,3))||!finite(t.paddingCss)||t.paddingCss<0||t.paddingCss>40))return {status:"HOLD_TARGET_AUTHORITY"};
 // Zoom high-to-low quality only inside same native clamp, maximal safe
 // target containment. Candidate cannot force a cramped full-screen zoom.
 const min=Math.max(12,minimumSize,v.orthographic_size*.5),max=Math.min(v.orthographic_size,145),start=Math.max(min,Math.min(preferredSize,max));
 for(let size=start;size<=max+.001;size+=.5){
  const boxes=targets.map(t=>{const b=bounds(t.points.map(p=>project(v,p,css,size)));return {id:t.id,type:t.type,b:[b[0]-t.paddingCss,b[1]-t.paddingCss,b[2]+t.paddingCss,b[3]+t.paddingCss]};});
  const loX=Math.max(...boxes.map(q=>q.b[2]-x1)),hiX=Math.min(...boxes.map(q=>q.b[0]-x0)),loY=Math.max(...boxes.map(q=>q.b[3]-y1)),hiY=Math.min(...boxes.map(q=>q.b[1]-y0));
  if(loX>hiX||loY>hiY)continue;
  const shift=[(loX+hiX)/2,(loY+hiY)/2],pan=[shift[0]*lw/cw,shift[1]*lh/ch];
  if(Math.abs(pan[0])>lw||Math.abs(pan[1])>lh)continue;
  return {status:"REQUEST_NATIVE_CAMERA_ONLY",pan,zoom:size/v.orthographic_size,targetSize:size,sourceSize:v.orthographic_size,predictedTargets:boxes.map(q=>({...q,b:q.b.map((n,i)=>n-shift[i%2])})),safeCssRect:[...safeCssRect],css:[...css],modelMutation:false,requiresFreshAuthoritativeSnapshot:true};
 }
 return {status:"HOLD_NO_SAFE_FIT",sourceSize:v.orthographic_size,modelMutation:false};
}
/** Post-request actual camera acceptance. Only use actual new native packet;
 * predicted geometry never counts as measured rendering or hit testing. */
export function verifyOpening({view,css,safeCssRect,targets,requireSize}){
 if(Math.abs(view.orthographic_size-requireSize)>.02)return {status:"HOLD_NATIVE_CAMERA_SIZE"};
 const rows=targets.map(t=>{const b=bounds(t.points.map(p=>project(view,p,css)));return {id:t.id,type:t.type,b:[b[0]-t.paddingCss,b[1]-t.paddingCss,b[2]+t.paddingCss,b[3]+t.paddingCss]};});
 const [x0,y0,x1,y1]=safeCssRect,fail=rows.filter(q=>q.b[0]<x0-.1||q.b[1]<y0-.1||q.b[2]>x1+.1||q.b[3]>y1+.1);
 return {status:fail.length?"HOLD_ACTUAL_TARGET_CLIPPED":"PASS_ACTUAL_PACKET_PROJECTION_ONLY",rows,fail,requiresActualRawTouchAndPixels:true};
}
