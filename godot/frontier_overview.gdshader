shader_type canvas_item;
render_mode unshaded;
uniform sampler2D sight : filter_nearest, repeat_disable;
void fragment(){
	float seen=texture(sight,UV).r;
	vec3 terrain=texture(TEXTURE,UV).rgb;
	float explored=step(0.1,seen);
	float visible=step(0.8,seen);
	vec3 paper=mix(vec3(0.055,0.075,0.081),terrain*0.56,explored);
	COLOR=vec4(mix(paper,terrain,visible),1.0);
}
