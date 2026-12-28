"""Explicit private WebGL2 native-work-phase construction material port.

Only additive files. Integrator runs transform_scene/transform_launch on named
copies after any other transforms; overlay() supplies new module files.
"""
from pathlib import Path
import hashlib

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("unexpected construction anchor "+a[:140])
    return s.replace(a,b,1)

def transform_scene(s):
    s=once(s,"from './current-native-construction-source-art.mjs'","from './compatibility-native-construction-art.mjs'")
    s=once(s,'candidateNativeConstructionSourceArt&&(candidateNativeConstructionStage||!candidateMatureGarrison||!nativeConstructionStageBase||!nativeConstructionStageManifestPin||!nativeConstructionStagePrototypePin||expectedBackend!=="webgpu")','candidateNativeConstructionSourceArt&&(candidateNativeConstructionStage||!candidateMatureGarrison||!nativeConstructionStageBase||!nativeConstructionStageManifestPin||!nativeConstructionStagePrototypePin||!explicitCastleGL||expectedBackend!=="webgl2")')
    s=once(s,"if(stageArtV2&&kind==='site'&&!a.done&&['housing','barracks','stable','market','storehouse'].includes(a.kind)){","if(stageArtV2&&kind==='site'&&!a.done&&['housing','barracks'].includes(a.kind)&&a.construction_art_pose?.construction_progress){")
    return s

def transform_launch(s):
    return once(s,'candidateGarrisonPrecinct:true,drawLease,','candidateGarrisonPrecinct:true,candidateNativeConstructionSourceArt:true,candidateNativeConstructionProgressArt:true,nativeConstructionStageBase:local("construction-stage/"),nativeConstructionStageManifestPin:{file:"manifest.json",bytes:cfg.assets["construction-stage/manifest.json"].bytes,sha256:cfg.assets["construction-stage/manifest.json"].sha256},nativeConstructionStagePrototypePin:{file:"actual-stage-prototypes-v2.json",bytes:cfg.assets["construction-stage/actual-stage-prototypes-v2.json"].bytes,sha256:cfg.assets["construction-stage/actual-stage-prototypes-v2.json"].sha256},drawLease,')

def overlay(package):
    p=Path(package)
    original=(p/'runtime/current-native-construction-source-art.mjs').read_text()
    new=once(original,"from './current-construction-progress-geometry.mjs'","from './compatibility-construction-progress-geometry.mjs'")
    new=once(new,"ck(renderer?.backend?.isWebGPUBackend===true,'actual WebGPU scope');","ck(renderer?.backend?.isWebGLBackend===true&&['127.0.0.1','localhost'].includes(location.hostname)&&progressArt===true,'explicit actual loopback WebGL2 work progression scope');")
    # Use the exact source texture on physical materials for compatibility,
    # including soil. No imitation of native shader parity.
    new=once(new,"m=new T.MeshPhysicalNodeMaterial({name:'VC actual WeatheredOccupiedEarth',side:T.DoubleSide,roughness:.97,metalness:0,specularIntensity:0});const p=positionWorld.xz,stone=texture(maps.get('soil'),p.mul(.91)).rgb,wear=broad(p.mul(.7)).add(broad(p.mul(2.8)).mul(.28)),earth=mix(vec3(.25,.20,.145),vec3(.49,.415,.30),wear.mul(.76).clamp(0,1));m.colorNode=mix(earth,stone.mul(vec3(.76,.72,.66)),.48);m.specularIntensityNode=float(0);","m=new T.MeshStandardMaterial({name:'VC source earth construction compatibility',side:T.DoubleSide,roughness:.97,metalness:0,color:0xc6b49a,map:maps.get('soil')});")
    new=once(new,"m=new T.MeshPhysicalNodeMaterial({name:'VC actual stage '+r.family,side:T.FrontSide,color,roughness:r.roughness,metalness:0,map:maps.get(r.family),specularIntensity:4*r.metallic_specular*r.metallic_specular});","m=new T.MeshStandardMaterial({name:'VC actual source stage '+r.family,side:T.FrontSide,color,roughness:r.roughness,metalness:0,map:maps.get(r.family)});")
    new=once(new,"actual_progress_cast_shadow:extra.batches.length>0,actual_not_final_complete_art:true","actual_progress_cast_shadow:extra.batches.length>0,actual_not_final_complete_art:true,actual_three_backend:'webgl2',full_shader_equivalence:false")
    # Native geometry, soil, and work-phase authority remain unchanged.
    geometry=(p/'runtime/current-construction-progress-geometry.mjs').read_text()
    geometry=once(geometry,"if(phase<2)return;\n // Actual role-specific frame","if(phase<2)return;\n // Braced scaffold platforms become wider and visibly support later roof work.\n if(plan.upper||plan.court){for(const [x,z] of [[x0,z0],[x1,z1]]){const zz=z===z0?z+.34:z-.34;row(wood,[x,low*.45,z],[x,low*.91,zz],.066);}\n for(const x of [x0+.16,x1-.16])for(let i=1;i<4;i++){const z=z0+(z1-z0)*i/4;row(wood,[x,low+.045,z-.085],[x,low+.045,z+.085],.125,.05);}}\n // Actual role-specific frame")
    geometry=once(geometry,"const side=onX?z0:x0,bay=trussPos[1]-lo;","const side=onX?z0:x0,bay=trussPos[1]-lo;")
    geometry=once(geometry,"for(let i=0;i<4;i++){const f=(i+1)/5,sideAt=side+(across-side)*f,y=plan.eave+(plan.ridge-plan.eave)*f+.045;row(wood,point(lo+.018,sideAt,y),point(lo+bay-.018,sideAt,y),.085,.048);}\n}","for(let i=0;i<4;i++){const f=(i+1)/5,sideAt=side+(across-side)*f,y=plan.eave+(plan.ridge-plan.eave)*f+.045;row(wood,point(lo+.018,sideAt,y),point(lo+bay-.018,sideAt,y),.085,.048);}\n // Additional sheathing over alternating strips in the second bay remains deliberately incomplete.\n if((plan.upper||plan.court)&&trussPos.length>=3){const start=trussPos[1],end=trussPos[2];for(const f of [.19,.37,.62,.81]){const x=side+(across-side)*f,y=plan.eave+(plan.ridge-plan.eave)*f+.045;row(wood,point(start+.025,x,y),point(end-.025,x,y),.09,.048);}}\n}")
    return {'runtime/compatibility-native-construction-art.mjs':new.encode(),'runtime/compatibility-construction-progress-geometry.mjs':geometry.encode()}
