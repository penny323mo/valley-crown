import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r53-spacing-render-admission.mjs";
/** Source-only exact square/axial geometry for an opt-in R190-derived renderer.
 * No authoritative map generation or movement. Actual browser admission remains separate.
 */
export const MAPS=Object.freeze({2:Object.freeze({radius:98,width:197,hex:false}),4:Object.freeze({radius:128,width:257,hex:false}),6:Object.freeze({radius:168,width:337,hex:true})});
const S=Math.sqrt(3),eps=1e-7,m=.85,check=(c,s)=>{if(!c)throw Error("HOLD_ACTUAL_MAP "+s)};
const integer=Number.isSafeInteger, finite=Number.isFinite;
export function domain(t,q,r){return integer(q)&&integer(r)&&Math.max(Math.abs(q),Math.abs(r),t.hex?Math.abs(q+r):0)<t.radius;}
export function cellIndex(t,q,r){return domain(t,q,r)?(r+t.radius)*t.width+q+t.radius:-1;}
export function physicalCenter(t,q,r){check(integer(q)&&integer(r),"noninteger cell");return [t.cell_m*(q+(t.hex?.5*r:0)),t.cell_m*(t.hex?S*.5*r:r)];}
export function fractionalCell(t,x,z){check(finite(x)&&finite(z),"nonfinite physical coordinate");const r=z/(t.cell_m*(t.hex?S*.5:1));return [x/t.cell_m-(t.hex?.5*r:0),r];}
// Native uses nearest physical center across one-cell axial area. Equal-distance
// boundaries are intentionally not assignable by this new presentation helper.
export function uniqueCell(t,x,z){
 const f=fractionalCell(t,x,z),q0=Math.round(f[0]),r0=Math.round(f[1]);let near=null,best=Infinity,second=Infinity;
 for(let dr=-1;dr<=1;dr++)for(let dq=-1;dq<=1;dq++){
  if(t.hex&&Math.abs(dq+dr)>1)continue;
  const q=q0+dq,r=r0+dr,[a,b]=physicalCenter(t,q,r),d=(a-x)**2+(b-z)**2;
  if(d<best){second=best;best=d;near=[q,r];}else if(d<second)second=d;
 }
 if(!near||second-best<=eps*t.cell_m*t.cell_m||!domain(t,...near))return null;return near;
}
export function strictInterior(t,dq,dr){
 if(!t.hex)return Math.max(Math.abs(dq),Math.abs(dr))<.5-eps;
 const x=dq+.5*dr,z=S*.5*dr;return Math.max(Math.abs(x),Math.abs(.5*x+S*.5*z),Math.abs(-.5*x+S*.5*z))<.5-eps;
}
// Clockwise on XZ yields actual +Y winding. All offsets are actual physical
// Voronoi vertices, not rectangular pseudo-hex geometry.
export function cellPolygon(t,q,r){
 check(domain(t,q,r),"polygon outside true map");const [x,z]=physicalCenter(t,q,r),a=t.cell_m/2,b=t.cell_m/(2*S);
 const offsets=t.hex?[[0,2*b],[a,b],[a,-b],[0,-2*b],[-a,-b],[-a,b]]:[[-a,-a],[-a,a],[a,a],[a,-a]];
 return offsets.map(([dx,dz])=>[x+dx,z+dz]);
}
const known=k=>[1,2,3].includes(k);
export const decode=b=>Uint8Array.from(atob(b),c=>c.charCodeAt(0));
export function actualTerrain(s,count){
 const g=MAPS[count],t=s?.terrain,a=s?.terrain_art_current;check(g&&s.active===true&&isAdmittedSpacingFrame(s)&&s.seat===0&&t.hex===g.hex&&t.radius===g.radius&&t.width===g.width&&Math.abs(t.cell_m-m)<1e-6,"exact count/lineage/map");
 // No new broad scope merely by editing dimensions. 2P and 6P require R190 actual packet's exact provenance fields.
 if(count!==4){check(a?.eligible&&a.actual_map_count===count&&a.actual_map_radius===g.radius&&a.actual_map_width===g.width&&a.hex===g.hex&&a.coordinate_space===(g.hex?"axial_qr":"square_xz"),"exact native map authority");const b=a.cell_basis_world_xz,expected=g.hex?[[m,0],[m*.5,m*S*.5]]:[[m,0],[0,m]];check(b?.length===2&&b.every((v,i)=>v.length===2&&v.every((n,j)=>Math.abs(n-expected[i][j])<1e-6)),"actual basis");check(a.hex_subcell_strict_interior===g.hex,"actual physical subcell scope");}
 const current=t.current??decode(t.current_b64),explored=t.explored??decode(t.explored_b64),k=t.known??decode(t.known_terrain_b64);
 check([current,explored,k].every(x=>x.length===g.width*g.width),"exact terrain arrays");
 let currentCells=0,knownCells=0;
 for(let r=-g.radius;r<=g.radius;r++)for(let q=-g.radius;q<=g.radius;q++){
  const i=(r+g.radius)*g.width+q+g.radius,d=domain(t,q,r);
  check([0,1,2,3,255].includes(k[i]),"terrain code");
  if(!d)check(!current[i]&&!explored[i]&&k[i]===255,"physical off-map data");
  else{check(k[i]!==255,"off-map code inside valid domain");check(!current[i]||(explored[i]&&known(k[i])),"hidden current data");check(explored[i]||!known(k[i]),"hidden explored terrain");if(current[i])currentCells++;if(explored[i]&&known(k[i]))knownCells++;}
 }
 return {...t,current,explored,known:k,currentCells,knownCells,count};
}
// True current/explored terrain mesh assignment. vcCell attribute is constant
// over each triangle; shaders must use it, not axial rounding from world pixels.
export function buildKnownGeometry(t){
 const position=[],normal=[],uv=[],vcCell=[],groups=Array.from({length:6},()=>[]);let cells=0,cur=0,triangles=0;
 const add=(x,y,z,q,r)=>{const i=position.length/3;position.push(x,y,z);normal.push(0,1,0);uv.push(x*.32,z*.32);vcCell.push(q,r);return i;};
 for(let r=-t.radius+1;r<t.radius;r++)for(let q=-t.radius+1;q<t.radius;q++){
  const i=cellIndex(t,q,r);if(i<0||!t.explored[i]||!known(t.known[i]))continue;const k=t.known[i],y=k===2?-.04:0,g=groups[k-1+(t.current[i]?0:3)],poly=cellPolygon(t,q,r);cells++;if(t.current[i])cur++;
  if(t.hex){const [x,z]=physicalCenter(t,q,r),c=add(x,y,z,q,r),ring=poly.map(([x,z])=>add(x,y,z,q,r));for(let j=0;j<6;j++){g.push(c,ring[j],ring[(j+1)%6]);triangles++;}}
  else{const a=poly.map(([x,z])=>add(x,y,z,q,r));g.push(a[0],a[1],a[2],a[0],a[2],a[3]);triangles+=2;}
 }
 check(cells===t.knownCells&&cur===t.currentCells,"physical known/current mesh count differs");
 const index=[],drawGroups=[];groups.forEach((g,i)=>{const start=index.length;for(const j of g)index.push(j);if(g.length)drawGroups.push({start,count:g.length,materialIndex:i});});
 return {position:new Float32Array(position),normal:new Float32Array(normal),uv:new Float32Array(uv),vcCell:new Float32Array(vcCell),index:new Uint32Array(index),groups:drawGroups,knownCells:cells,currentCells:cur,triangles,unknownGeometry:false,hex:t.hex};
}
// Uniform physical letterbox for presentation minimap, same transform for
// terrain raster, current marker, camera polygon and actual bounded native pan.
export function minimapTransform(t,width,height){
 check(width>0&&height>0,"minimap size");const x=t.radius*t.cell_m,z=x*(t.hex?S*.5:1),scale=Math.min(width/(x*2),height/(z*2)),cx=width/2,cy=height/2;
 return {worldToPixel:(x,z)=>[cx+x*scale,cy+z*scale],pixelToWorld:(x,y)=>[(x-cx)/scale,(y-cy)/scale],pixelToCell:(x,y)=>uniqueCell(t,(x-cx)/scale,(y-cy)/scale),bounds:[cx-x*scale,cy-z*scale,cx+x*scale,cy+z*scale]};
}
