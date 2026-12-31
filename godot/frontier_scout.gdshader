shader_type spatial;
render_mode unshaded, shadows_disabled, depth_draw_never, cull_disabled, fog_disabled;
uniform sampler2D vision : filter_linear, repeat_disable;
varying vec2 board_uv;
void vertex(){
	vec3 world=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	board_uv=(world.xz*33.0+vec2(480.0,255.0))/vec2(960.0,540.0);
}
void fragment(){
	vec2 sample_at=texture(vision,board_uv).rg;
	float seen=sample_at.r;
	float memory=smoothstep(0.03,0.38,seen);
	float visible=smoothstep(0.48,0.96,seen);
	// Fully unknown pixels are opaque, so no true terrain/river outline can
	// bleed through the ornamental cloud. Seen and explored stay distinct.
	vec3 fog_colour=mix(vec3(0.028,0.042,0.055),vec3(0.101,0.128,0.149),sample_at.g);
	ALBEDO=mix(fog_colour,vec3(0.098,0.123,0.137),memory);
	ALPHA=mix(1.0,0.53,memory)*(1.0-visible);
	// Outside the matte bounds, fade to the world clear colour. No added mesh or visibility.
	vec2 beyond=max(-board_uv,board_uv-vec2(1.0))*vec2(960.0,540.0);
	float apron=smoothstep(0.0,47.0,max(beyond.x,beyond.y));
	ALBEDO=mix(ALBEDO,vec3(0.035,0.043,0.051),apron);
	ALPHA=mix(ALPHA,1.0,apron);
	if (ALPHA<0.005) discard;
}
