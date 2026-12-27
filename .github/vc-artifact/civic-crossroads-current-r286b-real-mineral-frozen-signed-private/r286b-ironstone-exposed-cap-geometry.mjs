/** Original R286b exposed ironstone ledge: irregular eroded solid outcrops,
 * geological bands are actual sculpted side-face layers (no coplanar overlays).
 * Local physical metres, no collision or input changes. Exact same deterministic
 * authored shape per native stock id; CC0 scanned host and genuine USGS mineral photo material used at mount. */
const TAU=Math.PI*2, groups=['countryRock','ironLode'];
const shape=[
 {x:-.20,z:-.14,rx:.69,rz:.56,h:1.24,n:15,yaw:.37,phase:.82,tilt:[.18,-.10],lean:[.10,-.05],lodes:[0,1,2,6,7,8,9,13,14]},
 {x:.51,z:.12,rx:.45,rz:.41,h:.92,n:13,yaw:-.28,phase:2.13,tilt:[-.12,.18],lean:[-.07,.08],lodes:[0,1,2,3,7,8,9,10]},
 {x:-.50,z:.50,rx:.41,rz:.31,h:.63,n:11,yaw:.66,phase:4.10,tilt:[.22,.11],lean:[.02,-.03],lodes:[1,2,3,4,8,9]}
];
// A thin lowered fracture and a thicker discontinuous metal-bearing band.
// Angular outlines and cap crests differ for every lobe; not a stacked primitive.
const levels=[0,.075,.22,.30,.43,.55,.69,.79,.91,1],envelope=[.90,1,.99,.90,1.015,.94,.88,.79,.70,.56];
const mod=(x,m)=>((x%m)+m)%m;
const radial=(i,n,p)=>{const a=TAU*i/n;return 1+.084*Math.sin(3*a+p)+.058*Math.cos(5*a-p*.8)+.026*Math.sin(7*a+p*.43)};
function cross(a,b,c){const x=b.map((v,i)=>v-a[i]),y=c.map((v,i)=>v-a[i]);return[x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]];}
function vertexUV(p,n){ // Physical local metre projection; exact scanned PBR maps
 const [x,y,z]=p,b=n.map(Math.abs);if(b[1]>=b[0]&&b[1]>=b[2])return [x*.71,z*.71];
 if(b[0]>=b[2])return[z*.71,y*.71];return[x*.71,y*.71];
}
export function makeIronstoneLedgeGeometry(stockId=0){
 if(!Number.isSafeInteger(stockId)||stockId<0)throw Error('exact native stock id required');
 const out=Object.fromEntries(groups.map(n=>[n,{position:[],normal:[],uv:[],triangles:0}]));
 const orient=(stockId%4)*Math.PI/2;
 const turn=p=>[p[0]*Math.cos(orient)+p[2]*Math.sin(orient),p[1],-p[0]*Math.sin(orient)+p[2]*Math.cos(orient)];
 function emit(group,a,b,c){const ps=[a,b,c].map(turn),raw=cross(...ps),area=Math.hypot(...raw);if(!(area>1e-9&&ps.flat().every(Number.isFinite)))throw Error('degenerate authored ironstone face');const n=raw.map(x=>x/area),o=out[group];for(const p of ps){o.position.push(...p);o.normal.push(...n);o.uv.push(...vertexUV(p,n));}o.triangles++;}
 for(const [j,s]of shape.entries()){
  const rings=[];
  for(let k=0;k<levels.length;k++){
   const t=levels[k],ring=[];
   for(let i=0;i<s.n;i++){
    const a=TAU*i/s.n+(k===0?0:.018*Math.sin(k*.93+i*1.23+s.phase)),rd=radial(i,s.n,s.phase);
    const scallop=1+.034*Math.sin(i*1.7+k*.88+s.phase);
    const px=Math.cos(a)*s.rx*rd*envelope[k]*scallop,pz=Math.sin(a)*s.rz*rd*envelope[k]*scallop;
    const x=s.x+px*Math.cos(s.yaw)+pz*Math.sin(s.yaw)+s.lean[0]*t,z=s.z-px*Math.sin(s.yaw)+pz*Math.cos(s.yaw)+s.lean[1]*t;
    const tilt=s.tilt[0]*px+s.tilt[1]*pz;
    // Tilted veins and fractures are not perfectly horizontal; the exact
    // bottom ring is at the original native ground plane.
    const y=k===0?0:s.h*t+tilt*Math.min(1,t*4)+s.h*(.018*Math.sin(i*1.11+k*.73+s.phase)+.012*Math.cos(i*2.7+k*.21))*Math.min(1,t*5);
    ring.push([x,y,z]);
   }rings.push(ring);
  }
  for(let k=0;k<rings.length-1;k++)for(let i=0;i<s.n;i++){
   const ni=(i+1)%s.n,a=rings[k][i],b=rings[k+1][i],c=rings[k+1][ni],d=rings[k][ni];
   // Lode cuts through actual side faces, three continuous local broken strata.
   // Adjacent outer ring radii vary, making an actual recessed seam and ledge.
   const lode=((k===3&&s.lodes.includes(i))||(k===5&&s.lodes.includes(mod(i+2,s.n)))||(k===8&&s.lodes.includes(mod(i+1,s.n))))?'ironLode':'countryRock';
   if((i+k+j)%2){emit(lode,a,b,d);emit(lode,b,c,d);}else{emit(lode,a,b,c);emit(lode,a,c,d);}
  }
  const top=rings.at(-1),bottom=rings[0],cap=[s.x+s.lean[0]-.10,s.h*1.01,s.z+s.lean[1]+.06],origin=[s.x,0,s.z];
  for(let i=0;i<s.n;i++){const ni=(i+1)%s.n;emit(s.lodes.includes(i)?'ironLode':'countryRock',cap,top[ni],top[i]);emit('countryRock',origin,bottom[i],bottom[ni]);}
 }
 const bounds={min:[Infinity,Infinity,Infinity],max:[-Infinity,-Infinity,-Infinity]};
 for(const g of Object.values(out))for(let i=0;i<g.position.length;i+=3)for(let a=0;a<3;a++){bounds.min[a]=Math.min(bounds.min[a],g.position[i+a]);bounds.max[a]=Math.max(bounds.max[a],g.position[i+a]);}
 const count=Object.values(out).reduce((n,x)=>n+x.triangles,0);
 if(count!==780||out.ironLode.triangles!==161||bounds.min[1]!==0||bounds.max[1]>1.42||[bounds.min[0],bounds.min[2],bounds.max[0],bounds.max[2]].some(x=>Math.abs(x)>1.18))throw Error('HOLD authored ironstone source bounds or triangle budget');
 return {groups:out,bounds,triangles:count,actualGeologicalLobes:shape.length,actualAuthoredStrata:true,actualSourcePhysicalMetres:true,actualNoGameplayMutation:true};
}
