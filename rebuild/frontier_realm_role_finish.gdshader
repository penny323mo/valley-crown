shader_type spatial;
render_mode cull_disabled;
// Exactly the original hall geometry/role UV tags, one surface per hall.
// Real existing source texture maps, no texture copy/atlas bake, no added geometry.
uniform sampler2D stone_base : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D stone_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D stone_arm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D wood_base : source_color, filter_linear, repeat_enable;
uniform sampler2D wood_normal : hint_normal, filter_linear, repeat_enable;
uniform sampler2D roof_base : source_color, filter_linear, repeat_enable;
uniform sampler2D roof_normal : hint_normal, filter_linear, repeat_enable;
uniform float physical_model_scale = 1.4;
varying vec3 coords;
varying vec3 local_normal;
varying vec3 paint;
varying flat float surface_kind;
void vertex(){
	coords=VERTEX;
	local_normal=NORMAL;
	paint=COLOR.rgb;
	surface_kind=UV.x;
}
// Only projected texture coordinates are used; original UV constants are role tags,
// so normal map perturbation uses derivative-based view-space projected tangent axes.
vec3 projected_normal(vec3 n, vec3 p, vec2 uv, vec3 ns, float gain){
	vec3 dx=dFdx(p); vec3 dy=dFdy(p);
	vec2 ux=dFdx(uv); vec2 uy=dFdy(uv);
	float det=ux.x*uy.y-uy.x*ux.y;
	if(abs(det)<0.00000001){return n;}
	vec3 t=(dx*uy.y-dy*ux.y)*sign(det);
	vec3 b=(dy*ux.x-dx*uy.x)*sign(det);
	t-=n*dot(t,n); b-=n*dot(b,n);
	if(length(t)<0.00000001 || length(b)<0.00000001){return n;}
	return normalize(n+(normalize(t)*ns.x+normalize(b)*ns.y)*gain);
}
void fragment(){
	vec3 norm=abs(local_normal);
	vec2 xy=norm.y>0.55 ? coords.xz : (norm.x>norm.z ? coords.zy : coords.xy);
	vec3 oldpaint=OUTPUT_IS_SRGB ? paint : pow(max(paint,vec3(0.0)),vec3(2.2));
	// Keep role silhouette and dark doorway/cloth accents. Real source tonal variation,
	// mip filtering, and prior wall AO/roughness; no procedural noise as texture.
	float tile=surface_kind<.5 ? 1.55 : (surface_kind<1.5 ? 1.05 : 1.30);
	vec2 uv=xy*physical_model_scale/tile;
	// Existing stable wood/tile imports have no mips. Avoid sparkle on mobile:
	// fade high-frequency texture/normal contribution by actual projected coverage.
	float footprint=max(length(dFdx(uv)),length(dFdy(uv)));
	float coverage=1.0-smoothstep(.045,.14,footprint);
	vec3 albedo=oldpaint;
	vec3 ns=vec3(0.,0.,1.);
	float ao=1.;float rough=.96;float normal_gain=0.;
	if(surface_kind<.5){
		vec3 sampled=texture(stone_base,uv).rgb;
		albedo=mix(oldpaint,sampled,.68);
		vec3 arm=texture(stone_arm,uv).rgb;
		ao=mix(1.,arm.r,.60);rough=mix(.92,arm.g,.55);
		ns=texture(stone_normal,uv).rgb*2.-1.;normal_gain=.23;
	}else if(surface_kind<1.5){
		albedo=mix(oldpaint,texture(wood_base,uv).rgb,.58*coverage);
		ns=texture(wood_normal,uv).rgb*2.-1.;normal_gain=.19*coverage;
		rough=.88;
	}else if(surface_kind<2.5){
		albedo=mix(oldpaint,texture(roof_base,uv).rgb,.62*coverage);
		ns=texture(roof_normal,uv).rgb*2.-1.;normal_gain=.20*coverage;
		rough=.88;
	}
	ALBEDO=albedo;
	NORMAL=projected_normal(normalize(NORMAL),VERTEX,uv,ns,normal_gain);
	AO=ao;AO_LIGHT_AFFECT=.15;ROUGHNESS=rough;SPECULAR=.06;
}
