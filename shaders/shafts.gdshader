shader_type canvas_item;
render_mode unshaded;
#include "scene.gdshaderinc"

// Volumetric light: each point of the air looks towards the sun or moon, and is darker the more walls
// and fighters stand in between. Drawn small and stretched, which keeps its shadows soft.
uniform sampler2D scenery : filter_linear, repeat_disable;
uniform sampler2D actors : filter_linear, repeat_disable;
uniform float shaft;

void fragment() {
	vec2 at = UV * SCREEN;
	vec2 step_by = (sun - at) / 22.0;
	float longest = 15.0;
	step_by *= min(1.0, longest / max(length(step_by), 0.001));
	vec2 walk = at + step_by * hash(floor(at) + fract(clock)) ;
	float seen = 0.0;
	float total = 0.0;
	float weight = 1.0;
	for (int i = 0; i < 22; i++) {
		vec2 uv = walk / SCREEN;
		float inside = step(0.0, uv.x) * step(uv.x, 1.0) * step(0.0, uv.y) * step(uv.y, 1.0);
		float block = max(texture(scenery, uv).a, texture(actors, uv).a * 0.8) * inside;
		seen += (1.0 - block) * weight;
		total += weight;
		weight *= 0.95;
		walk += step_by;
	}
	float clear = seen / total;
	float away = length(at - sun);
	float density = 0.35 + 0.95 * banks(at * vec2(1.0, 0.8) + vec2(cam * 0.6, 0.0), clock * 0.05);
	float reach = exp(-away / 240.0);
	COLOR = vec4(glow * shaft * density * reach * clear * clear * 0.62, 1.0);
}
