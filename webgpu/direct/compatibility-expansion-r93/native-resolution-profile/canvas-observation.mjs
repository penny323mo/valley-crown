// Read-only diagnostics; never calls getContext, mutates canvas/DPR or commands.
export function observeNativeResolution(canvas,logical){
 const r=canvas.getBoundingClientRect(),d=window.devicePixelRatio||1;
 const css=[r.width,r.height],backing=[canvas.width,canvas.height];
 const effective=css.map((v,i)=>v>0?backing[i]/v:null);
 const requested=css.map(v=>Math.floor(v*d));
 return {schema:'vc-r93-native-resolution-observation/1',actual_dom_measurement:true,
  logical_viewport:logical,css_rect:[r.x,r.y,...css],backing_dimensions:backing,
  reported_device_pixel_ratio:d,effective_backing_dpr:effective,
  requested_dimensions:requested,backing_pixels:backing[0]*backing[1],
  physical_display_pixel_verified:false,gpu_render_target_verified:false,
  full_dpr_match:requested.every((v,i)=>Math.abs(v-backing[i])<=1),
  canvas_css_image_rendering:getComputedStyle(canvas).imageRendering};
}
