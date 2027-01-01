shader_type canvas_item;
render_mode unshaded, blend_premul_alpha;

// Lights the sprites, and edges them with moonlight on the side that faces the moon.
uniform sampler2D world : filter_nearest;
uniform sampler2D light : filter_linear;
uniform vec2 moon;

void fragment() {
	vec2 pixel = vec2(1.0 / 640.0, 1.0 / 360.0);
	vec4 here = texture(world, UV);
	vec3 shine = texture(light, UV).rgb * 2.0;
	// Flames, blades and lit windows shine by themselves.
	float peak = max(here.r, max(here.g, here.b));
	float warm = smoothstep(0.25, 0.6, here.r - here.b) * smoothstep(0.55, 0.9, peak);
	float self = max(warm, smoothstep(0.8, 1.0, peak));
	vec3 color = here.rgb * mix(shine, vec3(1.08), self);
	// Light also catches on dark timber, which would otherwise stay black.
	color += max(shine - vec3(0.84, 0.86, 1.0), 0.0) * 0.2 * here.a * (1.0 - self);

	vec2 to_moon = normalize(moon - UV * vec2(640.0, 360.0));
	float open = 1.0 - texture(world, UV + to_moon * pixel * 1.1).a;
	open += 0.5 * (1.0 - texture(world, UV + to_moon * pixel * 2.2).a);
	float edge = open * smoothstep(0.9, 1.0, here.a) * (1.0 - self);
	color += vec3(0.3, 0.62, 0.8) * edge * 0.75;
	COLOR = vec4(color, here.a);
}
