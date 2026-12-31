shader_type spatial;
// Vertex alpha stores the material family, not opacity. Entire mesh remains opaque.
render_mode cull_disabled;
varying vec3 local_position;

void vertex() {
	local_position = VERTEX;
}

void fragment() {
	float metal = step(0.80, COLOR.a);
	float leather = step(0.45, COLOR.a) * (1.0 - metal);
	vec3 p = local_position;
	// Mip-like attenuation for procedural marks on an approximately 28px-tall unit.
	vec3 footprint = fwidth(p);
	float pixel = max(footprint.x,max(footprint.y,footprint.z));
	float broad = sin(p.x*17.0 + p.y*11.0 + p.z*15.0)*sin(p.y*12.0-p.z*18.0);
	float fine_weight = 1.0-smoothstep(0.009,0.034,pixel);
	float linen = cos(p.x*260.0+p.z*190.0)*cos(p.y*270.0);
	float brushed = sin((p.y + p.z*0.30)*191.0);
	float patina = broad * mix(0.13, 0.075, metal);
	float weave = fine_weight * mix(0.047*linen,0.038*brushed,metal);
	ALBEDO = COLOR.rgb * (1.0 + patina + weave);
	METALLIC = metal*0.39;
	SPECULAR = mix(mix(0.10,0.18,leather),0.30,metal);
	ROUGHNESS = mix(mix(0.95,0.87,leather),0.73,metal);
}
