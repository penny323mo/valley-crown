shader_type sky;
// Original broad, static directional radiance function for native PBR.
// No photographed/AI sky, no hidden world render, no texture upscaling.
// Compatibility stores radiance as non-linear RGB then scene.glsl converts
// it to linear before roughness-dependent BRDF and ambient sampling.
void sky() {
	float y = normalize(EYEDIR).y;
	vec3 horizon = vec3(0.63, 0.68, 0.70);
	vec3 zenith = vec3(0.43, 0.56, 0.72);
	vec3 earth = vec3(0.29, 0.25, 0.19);
	// Broad two-hemisphere diffuse field. No point sun in the environment:
	// the exact original DirectionalLight3D remains the only direct sun.
	float upper = smoothstep(0.0, 0.95, y);
	float lower = smoothstep(0.0, 0.85, -y);
	COLOR = y >= 0.0 ? mix(horizon, zenith, upper) : mix(horizon, earth, lower);
}
