/** Renderer-only original orchard furnishing. Physical metres; no resource,
 * selection target, collider, or simulation event. Faces are emitted into
 * the already admitted orchard mesh and roughness atlas by its caller. */
const TAU=Math.PI*2;
const wicker=['#6a4426','#9a6e3c','#b18a50','#77522d'];
const fruits=['#a94330','#c76336','#ca9b48','#803b2a','#b8a453'];
const cross=(a,b,c)=>{const u=b.map((x,i)=>x-a[i]),v=c.map((x,i)=>x-a[i]);return [u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];};
export function makeHarvestBasket({x,z,yaw=0,scale=1}={}){
 if(![x,z,yaw,scale].every(Number.isFinite)||scale<.65||scale>1)throw Error('invalid orchard basket transform');
 const rows=[];const p=(a,b,c)=>[Math.fround(x+scale*(a*Math.cos(yaw)+c*Math.sin(yaw))),Math.fround(.024+scale*b),Math.fround(z+scale*(-a*Math.sin(yaw)+c*Math.cos(yaw)))];
 const face=(a,b,c,color,fruit=false)=>{
  const n=cross(a,b,c),len=Math.hypot(...n);if(!(len>1e-8))throw Error('degenerate harvest furnishing');
  rows.push({points:[a,b,c],normal:n.map(v=>v/len),color,fruit});
 };
 const quad=(a,b,c,d,color)=>{face(a,c,b,color);face(a,d,c,color);};
 const n=10,ring=(r,h,i,phase=0)=>p(Math.cos(i*TAU/n+phase)*r,h,Math.sin(i*TAU/n+phase)*r);
 // A broad willow hamper, chamfered walls, real woven course profile
 // (each odd course protrudes slightly), contrasting wrapped rim and
 // dark inner lining. Not a solid barrel or paper sign.
 const courses=[[.22,.006],[.235,.045],[.253,.090],[.262,.136],[.284,.184],[.291,.223],[.310,.270],[.323,.296]];
 for(let j=0;j<courses.length-1;j++)for(let i=0;i<n;i++){
  const [r,h]=courses[j],[R,H]=courses[j+1],k=i+1;
  quad(ring(r,h,i),ring(r,h,k),ring(R,H,k),ring(R,H,i),wicker[(j+i%2)%wicker.length]);
 }
 // Woven lip cross section, real raised edge with tapered inner face.
 for(let i=0;i<n;i++){
  const k=i+1,oa=ring(.323,.296,i),ob=ring(.323,.296,k),ta=ring(.330,.321,i),tb=ring(.330,.321,k),
   ia=ring(.285,.321,i),ib=ring(.285,.321,k),la=ring(.259,.235,i),lb=ring(.259,.235,k);
  quad(oa,ob,tb,ta,wicker[1]);quad(ta,tb,ib,ia,wicker[2]);quad(ia,ib,lb,la,wicker[0]);
  face(p(0,.23,0),lb,la,'#4c3020');
 }
 // Five stylised low-frequency fruit silhouettes in the open basket, not
 // counters or a depiction of gameplay quantity. Distinct matte russet and
 // yellow apples, shallow asymmetries, smooth-to-low-poly readable from top.
 for(let k=0;k<5;k++){
  const phi=k*2.399963,dist=k===0?0:.153,fx=Math.cos(phi)*dist,fz=Math.sin(phi)*dist,
   fy=.274+.012*Math.sin(phi),r=.088+.007*Math.sin(k*2.1),N=7;
  const vertex=(j,i)=>{const t=j*Math.PI/4,a=i*TAU/N,s=Math.sin(t),q=.98+.10*Math.cos(3*a+phi);
   return p(fx+r*s*q*Math.cos(a),fy+r*.86*Math.cos(t)*(1-.10*Math.pow(Math.abs(Math.cos(t)),6)),fz+r*s*q*Math.sin(a));};
  for(let j=0;j<4;j++)for(let i=0;i<N;i++){
   const a=vertex(j,i),b=vertex(j+1,i),c=vertex(j+1,i+1),d=vertex(j,i+1);
   if(j>0)face(a,d,b,fruits[k],true);if(j<3)face(b,d,c,fruits[k],true);
  }
 }
 return rows;
}

/** Only complete accepted basket geometries are returned, not clipped stubs. */
export function chooseHarvestBasket({stockId,soilRadius,validate,boxFits,blocked}){
 if(!Number.isSafeInteger(stockId)||soilRadius<.85||typeof validate!=='function'||typeof boxFits!=='function'||typeof blocked!=='function')return null;
 // Favour the camera-facing diagonal, but allow deterministic alternatives.
 // All actual admission remains exact native triangle SAT + whole AABB.
 const angles=[Math.PI/4,Math.PI/12,5*Math.PI/12,-Math.PI/4,3*Math.PI/4,-3*Math.PI/4,Math.PI,-Math.PI/2];
 for(const scale of [1,.83,.68])for(const reach of [.73,.61,.50])for(const delta of angles){
  const a=delta+(stockId%5-2)*.071,x=Math.cos(a)*soilRadius*reach,z=Math.sin(a)*soilRadius*reach*.92,r=.334*scale;
  if(blocked(x,z,r)||!boxFits(x,z,r))continue;
  const faces=makeHarvestBasket({x,z,yaw:(stockId%7)*.47+delta,scale});
  if(faces.every(f=>validate(f.points)))return {faces,center:[x,z],radius:r,scale};
 }
 return null;
}
