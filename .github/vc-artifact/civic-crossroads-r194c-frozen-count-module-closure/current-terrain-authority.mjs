/** Actual count-aware authority for shader upload; pure source CPU validator. */
import {actualTerrain, domain, strictInterior, decode} from './actual-topology.mjs';
export const MAX_CROP=112, SHADER_SOURCE='3b35391a99f7dc22684781a4557d7e7a6890c1ad4d02b29abdbcdb4d03cc3978';
const ensure=(x,m)=>{if(!x)throw Error('HOLD exact current art '+m)};
export function validateCountAwareArt(s,count){
 ensure(count===2||count===6,'explicit count2/6 only');const t=actualTerrain(s,count),p=s.terrain_art_current;
 ensure(p?.schema==='vc-current-terrain-art/1'&&p.eligible&&p.source_shader_sha===SHADER_SOURCE&&p.gate_downsample_2x2_within_current_cell,'source shader/contract');
 const [ox,oz]=p.origin,[w,h]=p.size;
 ensure([ox,oz,w,h].every(Number.isSafeInteger)&&w>=1&&h>=1&&w<=MAX_CROP&&h<=MAX_CROP&&w*h*80<=1000000&&Math.abs(p.cell_m-t.cell_m)<1e-6,'actual crop bounds');
 const d=decode(p.design_b64),a=decode(p.authority_b64),r=decode(p.road_b64),c=decode(p.court_b64);
 ensure(d.length===w*h*4&&a.length===d.length&&r.length===w*h*36&&c.length===r.length,'actual crop byte count');
 let counts=[0,0,0,0],noncurrent=0,rejected3=0,rejected6=0;
 for(let z=0;z<h;z++)for(let x=0;x<w;x++){
  const q=ox+x,sr=oz+z,i=(z*w+x)*4,A=a.subarray(i,i+4),known=A[0]===255,gi=(sr+t.radius)*t.width+q+t.radius;
  ensure(A.every(v=>v===0||v===255)&&(!known||(domain(t,q,sr)&&t.current[gi]&&t.explored[gi]&&[1,2,3].includes(t.known[gi])))&&(!known?A.every(v=>v===0)&&d.subarray(i,i+4).every(v=>v===0):true),'hidden current authority payload');
  if(!known)noncurrent++;else for(let k=0;k<4;k++)counts[k]+=A[k]===255?1:0;
  for(let dz=0;dz<3;dz++)for(let dx=0;dx<3;dx++){
   const j=((z*3+dz)*w*3+x*3+dx)*4,inside3=!t.hex||strictInterior(t,(dx+.5)/3-.5,(dz+.5)/3-.5);
   const inside6=!t.hex||[0,1].every(yy=>[0,1].every(xx=>strictInterior(t,(dx*2+xx+.5)/6-.5,(dz*2+yy+.5)/6-.5)));
   if(known&&!inside3)rejected3++;if(known&&A[3]&&inside3&&!inside6)rejected6++;
   ensure((A[1]&&inside3||r.subarray(j,j+4).every(v=>v===0))&&(A[2]&&inside3||(!c[j]&&!c[j+1]))&&(A[3]&&inside3&&inside6||(!c[j+2]&&!c[j+3])),'physical same-cell source detail');
  }
 }
 ensure(counts.every((v,i)=>v===[p.current_count,p.reserved_count,p.paid_count,p.gate_count][i])&&counts[0]>0,'authority counts differ');
 if(t.hex)ensure(rejected3===2*counts[0]&&rejected3===p.hex_rejected_3x_current_samples&&rejected6===p.hex_rejected_6x_downsample_groups,'actual physical boundary counts differ');
 return {ox,oz,w,h,d,a,r,c,counts,noncurrent,rejected3,rejected6,hex:t.hex};
}
/** Exact conservative CPU analog of new shader sample UV derivation. Coarse
 * must follow immutable vcCell, and detail never addresses a neighboring cell.
 * Returns null detail for physical edge/axial rectangle/outside admitted center. */
export function sampleCell(t,cell,world,origin,extent){
 const [q,r]=cell,[x,z]=world,[ox,oz]=origin,[w,h]=extent;
 if(!domain(t,q,r)||q<ox||q>=ox+w||r<oz||r>=oz+h)return null;
 const fr=z/(.85*(t.hex?Math.sqrt(3)*.5:1)),fq=x/.85-(t.hex?.5*fr:0),dq=fq-q,dr=fr-r;
 const coarse=[(q-ox+.5)/MAX_CROP,(r-oz+.5)/MAX_CROP];
 if(!strictInterior(t,dq,dr)||Math.abs(dq)>=.5||Math.abs(dr)>=.5)return {coarse,detail:null};
 const ix=Math.floor((dq+.5)*3),iy=Math.floor((dr+.5)*3);
 if(!strictInterior(t,(ix+.5)/3-.5,(iy+.5)/3-.5))return {coarse,detail:null};
 return {coarse,detail:[((q-ox)*3+ix+.5)/(MAX_CROP*3),((r-oz)*3+iy+.5)/(MAX_CROP*3)]};
}
