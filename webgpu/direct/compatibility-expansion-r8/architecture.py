"""R8 original barracks roof reconstruction: monitor roof and weathered physical slate, unchanged native 21-cell actual paid authority."""
from pathlib import Path

BASE_TRIANGLES=4080
TOTAL=5226 # exact generated triangle inventory

def once(s,a,b):
 if s.count(a)!=1: raise ValueError('R8 barracks anchor '+a[:80])
 return s.replace(a,b,1)

ROOF=r'''
 // Full drill-hall roof reconstruction: open timber ridge monitor for a
 // covered medieval training hall, rather than a bare oversized roof prism.
 // No new base mass, gameplay capacity, collision, or approach obstruction.
 roof(1.2,E,R,-2.06,.38);
 let r8MainSlatePieces=0,r8MonitorSlatePieces=0,r8MonitorOpenings=0;
 const roofRow=rows.shingle;roofRow.colors=new Array(roofRow.positions.length).fill(1);
 // UVs remain on the licensed donor's repeat texture. Each tile has
 // individual neutral mineral tint and subtly varied cool/warm hue.
 function pigments(start,shade){
   while(roofRow.colors.length<start)roofRow.colors.push(1);
   for(let i=start;i<roofRow.positions.length;i+=3)roofRow.colors.push(...shade);
 }
 function slateQuad(a,b,c,d,n,uv,shade){
   const start=roofRow.positions.length;quad('shingle',a,b,c,d,n,uv);pigments(start,shade);
 }
 const loZ=-2.06,hiZ=.38,monitorStart=-1.70,monitorEnd=-.46;
 for(const sign of[-1,1]){
  const uv=p=>[p[2]*1.25,Math.hypot(p[0],p[1]-R)*1.25],normal=[sign*.65,1,0];
  const pt=(t,z,lift)=>[sign*1.20*(1-t),E+(R-E)*t+lift,z];
  for(let course=0;course<7;course++)for(let i=-1;i<13;i++){
   const stagger=course%2?.105:0,z0=Math.max(loZ,loZ+i*.21+stagger+.003),z1=Math.min(hiZ,loZ+(i+1)*.21+stagger-.003);
   if(z1-z0<.04)continue;
   const t0=course/7,t1=Math.min(.99,(course+1)/7+.036),y=.018+((course*11+i*7+43)%7)*.0018;
   const c=.70+((course*23+i*37+1000)%13)*.02;
   const pigment=[c*.96,c*.98,c*(1.0+((course+i+42)%3)*.015)];
   const a=pt(t0,z0,y+.023),b=pt(t0,z1,y+.023),c1=pt(t1,z1,y),d=pt(t1,z0,y);
   slateQuad(a,b,c1,d,normal,uv,pigment);
   slateQuad(a,pt(t0,z0,y-.003),pt(t0,z1,y-.003),b,[sign,-.1,0],uv,pigment.map(v=>v*.76));
   r8MainSlatePieces++;
  }
 }
 // Stable framing cuts across and saddles the actual existing roof planes.
 // Raised louver openings begin above the main roof's ridge so the view is
 // visibly open and no backface penetrates the front of a dark recess.
 const m={x:.34,z0:monitorStart,z1:monitorEnd,bottom:3.20,beam:3.55,eave:3.83,ridge:4.10};
 box('oak',-.34,.34,3.18,3.30,m.z0,m.z1);
 box('oak',-.36,.36,3.47,3.55,m.z0-.015,m.z1+.015);
 box('oak',-.36,.36,3.79,3.84,m.z0-.015,m.z1+.015);
 for(const sign of[-1,1]){
  const x0=Math.min(sign*.29,sign*.34),x1=Math.max(sign*.29,sign*.34);
  // The longitudinal timber rail connects the opening surround, with three
  // individual shaded airflow openings, broad sill and real louver blades.
  for(const z of[m.z0,m.z0+.42,m.z0+.82,m.z1-.055])box('oak',x0,x1,m.beam,m.eave,z,z+.055);
  for(let j=0;j<3;j++){
   const z=m.z0+.055+j*.41,Z=z+.30;
   const back=sign*.215;
   quad('dark',[back,m.beam+.025,z],[back,m.beam+.025,Z],[back,m.eave-.04,Z],[back,m.eave-.04,z],[sign,0,0]);
   for(let i=0;i<3;i++){
    const y=m.beam+.04+i*.071;
    const a=[sign*.35,y,z],b=[sign*.35,y,Z],c=[sign*.265,y+.048,Z],d=[sign*.265,y+.048,z];
    quad('wood',a,b,c,d,[sign,1,0]);quad('oak',a,d,[d[0],d[1]-.019,d[2]],[a[0],a[1]-.019,a[2]],[0,0,-1]);
    quad('oak',b,[b[0],b[1]-.019,b[2]],[c[0],c[1]-.019,c[2]],c,[0,0,1]);
   }
   r8MonitorOpenings++;
  }
  // Covered upper roof with deep eaves. Physical staggered scale textures are
  // smaller on the small monitor than the main hall.
  const at=(t,z,h)=>[sign*.44*(1-t),m.eave+(m.ridge-m.eave)*t+h,z],z0=m.z0-.09,z1=m.z1+.09,n=[sign*.27,.44,0],uv=p=>[p[2]*1.36,p[0]*1.36+p[1]*.3];
  slateQuad(at(0,z0,0),at(0,z1,0),at(1,z1,0),at(1,z0,0),n,uv,[.82,.85,.87]);
  quad('oak',at(0,z0,0),at(0,z1,0),at(0,z1,-.075),at(0,z0,-.075),[sign,0,0]);
  quad('wood',at(0,z0,-.075),at(0,z1,-.075),at(1,z1,-.075),at(1,z0,-.075),[0,-1,0]);
  for(let k=0;k<3;k++)for(let j=-1;j<10;j++){
   const a=Math.max(z0,z0+j*.17+(k%2)*.085+.003),b=Math.min(z1,z0+(j+1)*.17+(k%2)*.085-.003);
   if(b-a<.034)continue;
   const t=k/3,T=Math.min(.98,(k+1)/3+.035),c=.74+((k*17+j*13+200)%7)*.025,p=[c*.96,c,c*1.02];
   slateQuad(at(t,a,.033),at(t,b,.033),at(T,b,.018),at(T,a,.018),n,uv,p);
   slateQuad(at(t,a,.033),at(t,a,.011),at(t,b,.011),at(t,b,.033),[sign,-.1,0],uv,p.map(v=>v*.74));r8MonitorSlatePieces++;
  }
 }
 // End gables and their actual timber structure, coherent with original hall.
 for(const z of[m.z0,m.z1]){
  const sign=z===m.z0?-1:1;
  quad('daub',[-.32,m.beam,z],[.32,m.beam,z],[.32,m.eave,z],[-.32,m.eave,z],[0,0,sign]);
  tri('daub',[-.34,m.eave,z],[.34,m.eave,z],[0,m.ridge-.055,z],[0,0,sign]);
  const a=Math.min(z,z+sign*.034),b=Math.max(z,z+sign*.034);
  box('oak',-.035,.035,m.beam,m.ridge-.06,a,b);
  for(const x of[-.32,.26])box('oak',x,x+.06,m.beam,m.eave,a,b);
 }
 // Lead ridge cap of the raised monitor; excludes original old cap beneath.
 box('oak',-.035,.035,m.ridge-.035,m.ridge+.036,m.z0-.088,m.z1+.088);
'''

def geom(s):
 s=once(s,' roof(1.2,E,R,-2.06,.38);',ROOF)
 s=once(s,'const z0=-2.052+i*.303,z1=z0+.290;','const z0=-2.052+i*.303,z1=z0+.290;\n  if(z0<monitorEnd+.07&&z1>monitorStart-.07)continue;')
 s=once(s,' let triangles=0;for(const [k,r]of Object.entries(rows))',' while(roofRow.colors.length<roofRow.positions.length)roofRow.colors.push(1);\n if(roofRow.colors.length!==roofRow.positions.length)throw Error("R8 roof pigment array size");\n let triangles=0;for(const [k,r]of Object.entries(rows))')
 s=once(s,'actualOriginalDrillHallRoofRetained:true','actualOriginalDrillHallRoofRetained:false,actualR8RebuiltDrillHallRoof:true,actualR8PhysicalMainSlatePieces:r8MainSlatePieces,actualR8PhysicalMonitorSlatePieces:r8MonitorSlatePieces,actualR8RidgeMonitorOpenings:r8MonitorOpenings,actualR8MonitorPeak:4.136,actualR8OriginalFootprintAndGatePreserved:true')
 return s

def frontage(s):
 s=once(s,"./mature-garrison-geometry-precinct.mjs","./compatibility-r8-garrison-geometry.mjs")
 s=once(s,'data.triangles!==4080',f'data.triangles!=={TOTAL}')
 s=once(s,'const cloth=new T.MeshStandardMaterial','const shingle=materialContext.materials.get("shingle").clone();shingle.vertexColors=true;shingle.name="R8 weathered original slate, exact licensed shared maps";\n const cloth=new T.MeshStandardMaterial')
 s=once(s,"k==='wardenCloth'?cloth:materialContext.materials.get(k)","k==='wardenCloth'?cloth:k==='shingle'?shingle:materialContext.materials.get(k)")
 s=once(s,"if(k==='wardenCloth'){if(r.colors?.length","if(k==='wardenCloth'||k==='shingle'){if(r.colors?.length")
 s=once(s,'new_triangles:4080',f'new_triangles:{TOTAL}')
 s=once(s,'ashlar.dispose();cloth.dispose();','ashlar.dispose();cloth.dispose();shingle.dispose();')
 return s

def pilot(s):
 s=once(s,'./compatibility-garrison-frontage-precinct-host-r6.mjs','./compatibility-r8-garrison-frontage.mjs')
 s=once(s,'o.triangles!==4080',f'o.triangles!=={TOTAL}')
 s=once(s,'g.actualPreservedArchSegments!==12','g.actualR8RebuiltDrillHallRoof!==true||g.actualR8RidgeMonitorOpenings!==6||g.actualR8OriginalFootprintAndGatePreserved!==true||g.actualPreservedArchSegments!==12')
 return s

def transform_scene(s):
 return once(s,'./compatibility-garrison-pilot-host-r6.mjs','./compatibility-r8-garrison-pilot.mjs')

def overlay(p):
 p=Path(p)/'runtime'
 return {
  'runtime/compatibility-r8-garrison-geometry.mjs':geom((p/'mature-garrison-geometry-precinct.mjs').read_text()).encode(),
  'runtime/compatibility-r8-garrison-frontage.mjs':frontage((p/'compatibility-garrison-frontage-precinct-host-r6.mjs').read_text()).encode(),
  'runtime/compatibility-r8-garrison-pilot.mjs':pilot((p/'compatibility-garrison-pilot-host-r6.mjs').read_text()).encode(),
 }
