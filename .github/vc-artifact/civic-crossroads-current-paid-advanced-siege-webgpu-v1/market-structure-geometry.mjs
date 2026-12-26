/** Original fitted stone platform and joined timber covered arcade. Entire
 * visual footprint lies in central strip of exact native 21-cell cross. */
export const MARKET_HALL=Object.freeze({hall:{scale:[1.13,1.56,1.18],x:.06,y:.20,z:-1.0},stall:{scale:[.91,1.04,1.12],x:0,y:.20,z:.85},platform:{width:2.46,depth:3.57,y:.20,z:-.025},steps:[[1.48,.105,.20,1.935],[1.48,.16,.18,1.80]],connector:{eave:1.86,ridge:2.12,halfWidth:1.08,z0:-.305,z1:.045,roofDepth:.06},actualTriangles:{stone:36,timber:72,roof:24}});
const vsub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
export function marketStructureGeometry(){
 const rows={stone:{positions:[],normals:[],uv:[],indices:[]},timber:{positions:[],normals:[],uv:[],indices:[]},roof:{positions:[],normals:[],uv:[],indices:[]}};
 function tri(k,a,b,c,out){let n=cross(vsub(b,a),vsub(c,a));if(n.reduce((s,x,i)=>s+x*out[i],0)<0){[b,c]=[c,b];n=cross(vsub(b,a),vsub(c,a));}const L=Math.hypot(...n);if(L<=1e-9)throw Error('degenerate authored market face');n=n.map(x=>x/L);const row=rows[k],base=row.positions.length/3,axis=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),scale=k==='stone'?.62:k==='timber'?.85:.82;
  for(const p of[a,b,c]){row.positions.push(...p);row.normals.push(...n);row.uv.push(...(axis===1?[p[0]*scale,p[2]*scale]:axis===0?[p[2]*scale,p[1]*scale]:[p[0]*scale,p[1]*scale]));}row.indices.push(base,base+1,base+2);}
 function quad(k,a,b,c,d,n){tri(k,a,b,c,n);tri(k,a,c,d,n);}
 function box(k,x0,x1,y0,y1,z0,z1){const [a,b,c,d,e,f,g,h]=[[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]];quad(k,a,b,c,d,[0,-1,0]);quad(k,e,f,g,h,[0,1,0]);quad(k,a,d,h,e,[-1,0,0]);quad(k,b,c,g,f,[1,0,0]);quad(k,a,b,f,e,[0,0,-1]);quad(k,d,c,g,h,[0,0,1]);}
 const p=MARKET_HALL.platform;box('stone',-p.width/2,p.width/2,0,p.y,p.z-p.depth/2,p.z+p.depth/2);for(const [w,y,zD,z]of MARKET_HALL.steps)box('stone',-w/2,w/2,0,y,z-zD/2,z+zD/2);
 // Four short, real dressed-oak supports connected to the same platform,
 // plus two transverse headers. No hollow floating canopy.
 for(const x of[-1.02,1.02])for(const z of[-.25,-.005])box('timber',x-.065,x+.065,.20,1.79,z-.055,z+.055);
 for(const z of[-.25,-.005])box('timber',-1.08,1.08,1.75,1.875,z-.045,z+.045);
 // Two solid pitched shingle slopes, ridge joint exactly meets. Small
 // physical board thickness, true material UV, no overlapping flat planes.
 const {eave,ridge,halfWidth,z0,z1,roofDepth}=MARKET_HALL.connector;
 function slope(section){const front=section.map(p=>[p[0],p[1],z0]),back=section.map(p=>[p[0],p[1],z1]),cx=section.reduce((n,p)=>n+p[0],0)/4,cy=section.reduce((n,p)=>n+p[1],0)/4;quad('roof',...front,[0,0,-1]);quad('roof',...back,[0,0,1]);for(let j=0;j<4;j++){const l=(j+1)%4,p=section[j],q=section[l];quad('roof',front[j],front[l],back[l],back[j],[(p[0]+q[0])/2-cx,(p[1]+q[1])/2-cy,0]);}}
 slope([[-halfWidth,eave],[0,ridge],[0,ridge-roofDepth],[-halfWidth,eave-roofDepth]]);
 slope([[0,ridge],[halfWidth,eave],[halfWidth,eave-roofDepth],[0,ridge-roofDepth]]);
 for(const [kind,row]of Object.entries(rows)){row.triangles=row.indices.length/3;if(row.triangles!==MARKET_HALL.actualTriangles[kind])throw Error('exact authored market '+kind+' triangle budget');}return rows;
}
