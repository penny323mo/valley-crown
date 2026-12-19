shader_type spatial;
render_mode specular_disabled;
uniform vec3 base_color : source_color = vec3(0.31,0.29,0.26);
uniform float timber = 0.0;

float hash2(vec2 p){
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q,q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}
float grit(vec2 p){
	vec2 i=floor(p), f=fract(p);
	f=f*f*(3.0-2.0*f);
	return mix(mix(hash2(i),hash2(i+vec2(1,0)),f.x),mix(hash2(i+vec2(0,1)),hash2(i+1.0),f.x),f.y);
}
void fragment(){
	// UV in physical metres along the slope. Keep silhouettes and restrained color at mobile scale.
	vec2 uv=UV;
	vec2 pitch=mix(vec2(0.17,0.112),vec2(0.126,0.166),timber);
	vec2 layer=uv/pitch;
	vec2 fw=min(fwidth(layer),vec2(1.0));
	float detail=1.0-smoothstep(0.36,1.0,max(fw.x,fw.y));
	float row=floor(layer.y);
	vec2 stagger=vec2(layer.x + 0.5*mod(row,2.0) + 0.16*hash2(vec2(row,18.0)),layer.y);
	float course=fract(stagger.y+0.025*grit(vec2(uv.x*19.0,row)));
	float seam=abs(fract(stagger.x)-0.5);
	float aa_x=max(fw.x*0.55,0.014);
	float aa_y=max(fw.y*0.65,0.018);
	float joint=(1.0-smoothstep(0.022,0.026+aa_x,seam))*smoothstep(0.05,0.30,course);
	float overlap=1.0-smoothstep(0.006,0.064+aa_y,course);
	float lip=smoothstep(0.10,0.16,course)*(1.0-smoothstep(0.16,0.29,course));
	float tile=hash2(vec2(floor(stagger.x+0.5),row))-.5;
	float scale=grit(uv*vec2(30.0,28.0))-0.5;
	float split=grit(uv*vec2(90.0,11.0))-0.5;
	float wear=grit(uv*vec2(2.2,3.3))-0.5;
	float fine=clamp(1.0-fw.x*3.5,0.0,1.0);
	float gain=1.0+0.11*wear+detail*(0.115*tile-0.18*joint-0.27*overlap+0.12*lip+fine*(0.10*scale+0.12*timber*split));
	vec3 moss=vec3(0.10,0.105,0.061);
	float patches=smoothstep(0.70,0.94,grit(uv*vec2(4.0,3.1)));
	ALBEDO=mix(base_color * gain,moss,0.15*patches);
	ROUGHNESS=0.96;
}
