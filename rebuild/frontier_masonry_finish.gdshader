shader_type spatial;
render_mode specular_disabled, cull_disabled;
// Local stone layering. No texture, screen pass, temporal effect or extra draw.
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

float dust_hash(vec2 p){
	vec3 a=fract(vec3(p.xyx)*vec3(0.1031,0.11369,0.13787));
	a+=dot(a,a.zxy+19.19);
	return fract((a.x+a.y)*a.z);
}
float grit(vec2 p){
	vec2 i=floor(p);
	vec2 f=fract(p);
	f=f*f*(3.0-2.0*f);
	return mix(mix(dust_hash(i),dust_hash(i+vec2(1.0,0.0)),f.x),
		mix(dust_hash(i+vec2(0.0,1.0)),dust_hash(i+1.0),f.x),f.y);
}
void fragment(){
	vec3 norm=abs(local_normal);
	vec2 p=norm.y>0.55 ? coords.xz : (norm.x>norm.z ? coords.zy : coords.xy);
	vec2 aa=fwidth(p);
	float mid=1.0-smoothstep(0.05,0.14,max(aa.x,aa.y));
	float fine=1.0-smoothstep(0.022,0.071,max(aa.x,aa.y));
	float warmth=grit(p*vec2(3.7,4.9)+vec2(3.1,7.4));
	float small=grit(p*vec2(21.0,27.0))-0.5;
	vec3 pigment=paint;
	if (surface_kind<0.5){
		// Soft course furrows describe worn rough blocks at full play zoom.
		// Feather by pixel coverage so fine mortar does not sparkle in pans.
		float layer = p.y*7.2+0.31*warmth;
		float row = floor(layer);
		float joint_axis=p.x*4.5+row*0.50+warmth*0.18;
		float joint=min(fract(joint_axis),1.0-fract(joint_axis));
		float bed=min(fract(layer),1.0-fract(layer));
		float bed_px=max(0.05,aa.y*5.0);
		float joint_px=max(0.03,aa.x*3.0);
		float seam=(1.0-smoothstep(0.006,0.017+bed_px,bed))*0.16;
		seam+=(1.0-smoothstep(0.010,0.020+joint_px,joint))*0.09;
		float damp=(1.0-smoothstep(0.0,0.74,coords.y))*(0.4+0.6*warmth);
		float gain=0.93+0.24*(warmth-0.5)+fine*small*0.14-mid*seam-0.15*damp;
		pigment=paint*gain*mix(vec3(0.97,0.99,1.02),vec3(1.06,1.01,0.92),warmth);
	}else if (surface_kind<1.5){
		// Lengthwise streaks with slow bends, not checkerboard wood tiles.
		float grain=sin((p.x+warmth*0.026)*97.0)*fine;
		pigment=paint*(0.88+0.28*warmth+0.12*grain);
	}else if (surface_kind<2.5){
		pigment=paint*(0.91+warmth*0.15+fine*small*0.15);
	}
	ALBEDO=OUTPUT_IS_SRGB ? pigment : pow(max(pigment,vec3(0.0)),vec3(2.2));
	ROUGHNESS=0.96;
}
