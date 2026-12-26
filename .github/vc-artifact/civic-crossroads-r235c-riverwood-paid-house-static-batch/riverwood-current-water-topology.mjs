/** Actual square Riverwood current-cell subcell art. No gameplay geometry,
 * no unknown texture inference, no new traversable/collision cells. */
import {actualTerrain,cellIndex,cellPolygon,physicalCenter} from './actual-topology.mjs';
const SUB=4,CAP=2.55,EPS=1e-6,N=[[-1,0],[0,1],[1,0],[0,-1]];
const ck=(p,m)=>{if(!p)throw Error('HOLD_R224_CURRENT_TOPOLOGY '+m)};
function code(t,q,r){const i=cellIndex(t,q,r);return i>=0&&t.current[i]&&t.explored[i]?t.known[i]:0;}
function segment(p,a,b){const x=b[0]-a[0],z=b[1]-a[1],k=Math.max(0,Math.min(1,((p[0]-a[0])*x+(p[1]-a[1])*z)/(x*x+z*z)));return Math.hypot(p[0]-a[0]-k*x,p[1]-a[1]-k*z);}
function exactSquare(t){ck(t.count===4&&t.hex===false&&t.width===257&&t.radius===128&&Math.abs(t.cell_m-.85)<EPS,'exact actual square count');}
function boundaries(t,kind){
 const edges=[];for(let r=-t.radius+1;r<t.radius;r++)for(let q=-t.radius+1;q<t.radius;q++){
  if(code(t,q,r)!==kind)continue;const poly=cellPolygon(t,q,r);
  for(let i=0;i<4;i++){const [dx,dz]=N[i],neighbor=code(t,q+dx,r+dz);if(kind===2?(neighbor===1||neighbor===3):neighbor!==3)edges.push([poly[i],poly[(i+1)%4]]);}
 }
 return edges;
}
function distance(p,edges){let d=CAP;for(const [a,b]of edges)d=Math.min(d,segment(p,a,b));return d;}
function smooth(a,b,x){const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t);}
export function buildRiverwoodKnownGeometry(t){
 exactSquare(t);const p=[],normal=[],uv=[],vcCell=[],bank=[],groups=Array.from({length:6},()=>[]),edges=boundaries(t,2);let cells=0,cur=0,waterCells=0,waterVertices=0,bankVertices=0,triangles=0;
 function add(x,y,z,q,r,k){const i=p.length/3;p.push(x,y,z);normal.push(0,1,0);uv.push(x*.32,z*.32);vcCell.push(q,r);const d=k===2?distance([x,z],edges):CAP;bank.push(d);if(k===2){waterVertices++;if(d<=.42)bankVertices++;}return i;}
 for(let r=-t.radius+1;r<t.radius;r++)for(let q=-t.radius+1;q<t.radius;q++){
  const i=cellIndex(t,q,r);if(i<0||!t.explored[i]||![1,2,3].includes(t.known[i]))continue;const k=t.known[i],now=!!t.current[i],y=k===2?-.04:0,g=groups[k-1+(now?0:3)],poly=cellPolygon(t,q,r);cells++;if(now)cur++;
  if(k===2&&now){waterCells++;const n=SUB+1,o=p.length/3,[x,z]=physicalCenter(t,q,r),m=t.cell_m;
   for(let j=0;j<n;j++)for(let u=0;u<n;u++)add(x+m*(u/SUB-.5),y,z+m*(j/SUB-.5),q,r,2);
   for(let j=0;j<SUB;j++)for(let u=0;u<SUB;u++){const a=o+j*n+u;g.push(a,a+n,a+n+1,a,a+n+1,a+1);triangles+=2;}
  }else{const a=poly.map(([x,z])=>add(x,y,z,q,r,0));g.push(a[0],a[1],a[2],a[0],a[2],a[3]);triangles+=2;}
 }
 ck(cells===t.knownCells&&cur===t.currentCells&&waterVertices===waterCells*(SUB+1)**2,'exact known/current and current-water tessellation');
 const index=[],drawGroups=[];groups.forEach((g,i)=>{const start=index.length;index.push(...g);if(g.length)drawGroups.push({start,count:g.length,materialIndex:i});});
 // Every current water triangle must stay wholly in its authorized source cell.
 const waterGroup=groups[1];for(let i=0;i<waterGroup.length;i+=3){const a=waterGroup.slice(i,i+3),q=vcCell[a[0]*2],r=vcCell[a[0]*2+1],[x,z]=physicalCenter(t,q,r);ck(code(t,q,r)===2&&a.every(v=>vcCell[v*2]===q&&vcCell[v*2+1]===r&&Math.abs(p[v*3]-x)<=t.cell_m*.5+EPS&&Math.abs(p[v*3+2]-z)<=t.cell_m*.5+EPS),'actual current water triangles in exact cell');}
 return {position:new Float32Array(p),normal:new Float32Array(normal),uv:new Float32Array(uv),vcCell:new Float32Array(vcCell),waterBank:new Float32Array(bank),index:new Uint32Array(index),groups:drawGroups,knownCells:cells,currentCells:cur,triangles,unknownGeometry:false,hex:false,currentWaterCells:waterCells,currentWaterVertices:waterVertices,currentBankVertices:bankVertices,currentLandWaterSharedEdges:edges.length,actualWaterSubdivisions:SUB,noNewWaterCells:true};
}
export function actualRiverwoodTerrain(s){const t=actualTerrain(s,4);exactSquare(t);return t;}
