// Actual WebGPU diagnostic of the live camera + actor transforms. Not game art,
// never exposed as a game screenshot. Godot remains visible/authoritative.
// No geometry donors, fake game state, AI, saves, animation, or shader parity claim.
import * as T from "/__qa/three/three.webgpu.js";
export async function openLiveThree(){
  const canvas=document.createElement("canvas");
  const renderer=new T.WebGPURenderer({canvas,forceWebGL:false,antialias:false});
  await renderer.init();
  if(!renderer.backend?.isWebGPUBackend)throw Error("HOLD actual WebGPU backend missing");
  const scene=new T.Scene(),cam=new T.OrthographicCamera(),group=new T.Group(),markers=new Map();
  const geom=new T.SphereGeometry(.18,8,6),material=new T.MeshBasicMaterial({color:0xc6ac8c});
  scene.add(group);cam.matrixAutoUpdate=false;
  let lastViewport=null;
  return {
    backend:"webgpu",version:T.REVISION,
    sync(s){
      if(!s.active)throw Error("HOLD inactive bridge snapshot");
      const v=s.view,[x,y,w,h]=v.logical_rect,ratio=w/h;
      const height=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio;
      cam.left=-height*ratio/2;cam.right=height*ratio/2;cam.top=height/2;cam.bottom=-height/2;cam.near=v.near;cam.far=v.far;cam.updateProjectionMatrix();
      cam.matrix.fromArray([...v.basis[0],0,...v.basis[1],0,...v.basis[2],0,...v.position,1]);cam.matrixWorldNeedsUpdate=true;cam.updateMatrixWorld(true);
      if(!lastViewport||lastViewport[0]!==w||lastViewport[1]!==h){renderer.setPixelRatio(1);renderer.setSize(w,h,false);lastViewport=[w,h];}
      const live=new Set(s.actors.map(a=>a.id));
      for(const [id,node] of markers)if(!live.has(id)){group.remove(node);markers.delete(id);}
      for(const a of s.actors){let node=markers.get(a.id);if(!node){node=new T.Mesh(geom,material);group.add(node);markers.set(a.id,node);}node.position.fromArray(a.world);node.rotation.y=a.yaw;}
      // Real GPU render on a detached private diagnostics canvas. No output image.
      renderer.info.reset();renderer.render(scene,cam);
      let max_error=0;
      const rows=[];
      for(const a of s.actors){
        const n=markers.get(a.id),actual=n.position.toArray();max_error=Math.max(max_error,...actual.map((q,i)=>Math.abs(q-a.world[i])));
        const p=n.position.clone().project(cam);rows.push({id:a.id,world:actual,logical:[x+w*(.5+p.x/2),y+h*(.5-p.y/2)]});
      }
      return {backend:"webgpu",revision:T.REVISION,tick:s.tick,session:s.session,sequence:s.sequence,logical_rect:v.logical_rect,actor_count:markers.size,max_world_error:max_error,rows,draws:renderer.info.render.drawCalls??renderer.info.render.calls??null,diagnostic_geometry_only:true,game_render_replacement:false};
    },
    close(){geom.dispose();material.dispose();renderer.dispose();}
  };
}
