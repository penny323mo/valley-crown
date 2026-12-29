"""R21: source-authored dry meadow versus lush swards, natural forest edge.
Distinct real low grass + tall dry seedhead silhouettes at the same native cell
cap; no changed stock/terrain/road/fog authority, no new image payload.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1:raise ValueError('R21 terrain anchor '+repr(a[:120])+' count '+str(s.count(a)))
    return s.replace(a,b,1)

def transform_scene(s):
    return once(s,'./compatibility-terrain-meadow-r19.mjs','./compatibility-terrain-meadow-r21.mjs')

def transform_terrain(s):
    # Ground color follows the exact native moisture/fallow channel before
    # material variegation, with a deliberately soft texture-led boundary.
    s=once(s,'const exposedSoil=mix(color(new T.Color().setRGB(.438,.371,.251,T.SRGBColorSpace)),phTrack.mul(vec3(.91,.80,.65)),.50);','''const exposedSoil=mix(color(new T.Color().setRGB(.438,.371,.251,T.SRGBColorSpace)),phTrack.mul(vec3(.91,.80,.65)),.50);
  // R21: emphasize actual native fallow and wet field districts; these
  // are colored grass, never a new road, elevation or resource footprint.
  // Read the same D and licensed meadow samples already bound above.
  const nativeWet=smoothstep(.20,.68,D.b);
  const nativeFallow=smoothstep(.26,.72,D.a).mul(float(1).sub(nativeWet.mul(.72)));
  const shortGold=mix(color(new T.Color().setRGB(.60,.54,.31,T.SRGBColorSpace)),photoHue.mul(vec3(1.22,1.05,.71)),.40);
  const deepGrass=mix(color(new T.Color().setRGB(.21,.38,.20,T.SRGBColorSpace)),photoHue.mul(vec3(.54,.90,.52)),.33);
  const weathered=smoothstep(.18,.65,midWet.mul(.50).add(smallWet.mul(.34)).add(broadWet.mul(.16)));
  pasture=mix(pasture,deepGrass,nativeWet.mul(.48).mul(float(.72).add(weathered.mul(.28))));
  pasture=mix(pasture,shortGold,nativeFallow.mul(.56).mul(float(.78).add(weathered.mul(.22))));''')
    s=once(s,'const dryLeaf=color(new T.Color().setRGB(.428,.344,.217,T.SRGBColorSpace));','const dryLeaf=color(new T.Color().setRGB(.545,.386,.230,T.SRGBColorSpace));')
    s=once(s,'const humus=color(new T.Color().setRGB(.281,.237,.166,T.SRGBColorSpace));','const humus=color(new T.Color().setRGB(.246,.209,.149,T.SRGBColorSpace));')
    s=once(s,'let litter=mix(coarseLitter,dryLeaf,ochre.mul(.31));','let litter=mix(coarseLitter,dryLeaf,ochre.mul(.59));')
    s=once(s,'const fernMoss=tone.mul(vec3(.65,.85,.53));','const fernMoss=tone.mul(vec3(.58,.86,.51));')
    s=once(s,'actualR20Landscape:{','actualR21NativeWetFallowDistricts:true,actualR21PhotoTintAndForestLitterContrast:true,actualR21NoNewSamplerOrAuthority:true,actualR20Landscape:{')
    return s

HEATH=r'''// Mature golden grass: slender culms with three-dimensional side spikes,
// irregular raked foliage, darker stems and contrasting wheat-toned heads.
// This geometry is decorative, never a food resource or a crop object.
function heathGeometry(){
 const pos=[],col=[],indices=[],p=[0x4b5029,0x81783c,0xa38d4a,0xc6af6d,0xdfc78a,0x8c6a32].map(x=>new T.Color(x));
 const v=(x,y,z,c)=>{let i=pos.length/3;pos.push(x,y,z);col.push(p[c].r,p[c].g,p[c].b);return i;};
 const tri=(a,b,c)=>indices.push(a,b,c);
 const blade=(x,z,a,h,b,w)=>{const ca=Math.cos(a),sa=Math.sin(a),point=(d,y,u,c)=>v(x+ca*d-sa*u,y,z+sa*d+ca*u,c);const n=point(0,.004,-w,0);point(0,.004,w,0);point(b*.37,h*.46,-w*.65,1);point(b*.37,h*.46,w*.65,2);point(b,h,0,3);tri(n,n+1,n+2);tri(n+1,n+3,n+2);tri(n+2,n+3,n+4);};
 for(let i=0;i<16;i++){const a=i*2.399963+.41,r=.024+.012*(i%4);blade(Math.cos(a)*r,Math.sin(a)*r,a+.4*Math.cos(i),.17+.04*(i%5),.043+.012*(i%3),.012+.002*(i%3));}
 for(let i=0;i<5;i++){
  const a=i*2.399963+.9,ca=Math.cos(a),sa=Math.sin(a),x=ca*.049,z=sa*.049,h=.32+.043*(i%4),b=.033+.009*(i%2);
  for(let j=0;j<2;j++){const u=a+j*Math.PI*.5,c=Math.cos(u)*.008,s=Math.sin(u)*.008,st=v(x-c,.008,z-s,0);v(x+c,.008,z+s,0);v(x+ca*b+c*.44,h,z+sa*b+s*.44,2);v(x+ca*b-c*.44,h,z+sa*b-s*.44,1);tri(st,st+1,st+2);tri(st,st+2,st+3);}
  for(let j=0;j<3;j++){
   const a2=a+j*2.19,sy=h+.025*j,rr=.020-.004*j,xx=x+ca*b,zz=z+sa*b,c=Math.cos(a2),s=Math.sin(a2);
   for(const sign of [-1,1]){
    const n=v(xx,sy-.016,zz,5);v(xx+c*rr*sign-s*.008,sy+.010,zz+s*rr*sign+c*.008,3);v(xx+c*rr*.60*sign+s*.006,sy+.033,zz+s*rr*.60*sign-c*.006,4);tri(n,n+1,n+2);
   }
  }
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.setIndex(indices);g.computeVertexNormals();g.computeBoundingBox();return g;
}
// Exact admitted native design channels, little pattern for organic breaks.
// A uniform source descriptor must not become a hidden/new terrain class.
export function actualR21SwardFamily(wet,fallow,patch){
 if(![wet,fallow,patch].every(x=>Number.isFinite(x)&&x>=0&&x<=1))throw Error('actual native sward input');
 return fallow*.72+(1-wet)*.28+(.5-patch)*.18>.53?'dry-seedhead':'living-green';
}
'''

def meadow(s):
    s=once(s,'function geom(){return foliageGeometry(false);}', HEATH+'\nfunction geom(){return foliageGeometry(false);}')
    s=once(s,'scene.add(mesh);const vg=vergeGeom()', '''scene.add(mesh);
 const dg=heathGeometry(),dm=mat.clone(),dry=new T.InstancedMesh(dg,dm,CAP);dry.name='actual-current-fallow-golden-seedheads';dry.count=0;dry.frustumCulled=false;dry.castShadow=false;dry.receiveShadow=true;dry.instanceMatrix.setUsage(T.DynamicDrawUsage);scene.add(dry);
 const vg=vergeGeom()''')
    # Three invalidation locations: explicitly include both templates.
    if s.count('mesh.count=verge.count=shore.count=under.count=0')!=3:raise ValueError('expected 3 clear anchors')
    s=s.replace('mesh.count=verge.count=shore.count=under.count=0','mesh.count=dry.count=verge.count=shore.count=under.count=0')
    s=once(s,'if(score>=chance)continue;list.push({cx,cz,side,score,lush,patch});','if(score>=chance)continue;const family=side?"living-green":actualR21SwardFamily(lush,D[i+3]/255,patch);list.push({cx,cz,side,score,lush,patch,family});')
    s=once(s,'mesh.count=0;let shoulder=0;for(const c of list.slice(0,CAP))','mesh.count=dry.count=0;let shoulder=0;for(const c of list.slice(0,CAP))')
    s=once(s,'const b=g.boundingBox.clone().applyMatrix4(M);if(b.min.x<c.cx*m-m*.5+1e-5||b.max.x>c.cx*m+m*.5-1e-5||b.min.z<c.cz*m-m*.5+1e-5||b.max.z>c.cz*m+m*.5-1e-5)throw Error(\'actual decorative geometry outside current cell\');mesh.setMatrixAt(mesh.count++,M);if(c.side)shoulder++;}mesh.instanceMatrix.needsUpdate=true;',
      '''const isDry=c.family==='dry-seedhead',target=isDry?dry:mesh,shape=isDry?dg:g;
  const b=shape.boundingBox.clone().applyMatrix4(M);if(b.min.x<c.cx*m-m*.5+1e-5||b.max.x>c.cx*m+m*.5-1e-5||b.min.z<c.cz*m-m*.5+1e-5||b.max.z>c.cz*m+m*.5-1e-5)throw Error('actual decorative geometry outside current cell');target.setMatrixAt(target.count++,M);if(c.side)shoulder++;}mesh.instanceMatrix.needsUpdate=true;dry.instanceMatrix.needsUpdate=true;''')
    s=once(s,'actualTufts:mesh.count,','actualTufts:mesh.count+dry.count,actualR21LivingGrass:mesh.count,actualR21FallowSeedheads:dry.count,actualR21NativeWetFallowSwardClassifier:true,actualR21DryTemplateTriangles:dg.index.count/3,actualR21DrySeedheadsFiveCulms16Blades:true,actualR21SameCombinedOpenMeadowCap:CAP,')
    s=once(s,'(mesh.count*g.index.count+verge.count*vg.index.count+shore.count*sg.index.count+under.count*ug.index.count)/3','(mesh.count*g.index.count+dry.count*dg.index.count+verge.count*vg.index.count+shore.count*sg.index.count+under.count*ug.index.count)/3')
    s=once(s,'drawBatches:Number(mesh.count>0)+Number(verge.count>0)','drawBatches:Number(mesh.count>0)+Number(dry.count>0)+Number(verge.count>0)')
    s=once(s,'actualR12SameMeshAndInstanceCeilings:true','actualR12SameMeshAndInstanceCeilings:false')
    s=once(s,'actualR10SameMeshAndInstanceCeilings:true','actualR10SameMeshAndInstanceCeilings:false')
    s=once(s,'mesh.removeFromParent();verge.removeFromParent();','mesh.removeFromParent();dry.removeFromParent();verge.removeFromParent();')
    s=once(s,'mesh.dispose();verge.dispose();','mesh.dispose();dry.dispose();verge.dispose();')
    s=once(s,'g.dispose();vg.dispose();','g.dispose();dg.dispose();vg.dispose();')
    s=once(s,'mat.dispose();vm.dispose();','mat.dispose();dm.dispose();vm.dispose();')
    # Woodland understory use recognizable fern green rather than yellow.
    s=once(s,'palette=[0x294425,0x43652d,0x668843,0x849d50,0x9fba69]','palette=[0x233c23,0x365b30,0x557b3d,0x7d9e51,0xa0bc6e]')
    return s

def overlay(p):
    d=Path(p)/'runtime'
    return {'runtime/compatibility-terrain-meadow-r21.mjs':meadow((d/'compatibility-terrain-meadow-r19.mjs').read_text()).encode()}
