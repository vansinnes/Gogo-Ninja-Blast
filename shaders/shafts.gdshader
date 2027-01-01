shader_type canvas_item;
render_mode unshaded;
#include "scene.gdshaderinc"

// Volumetric light: each point of the air looks towards the sun or moon, and is darker the more walls
// and fighters stand in between. Drawn small and stretched, which keeps its shadows soft.
uniform sampler2D scenery : filter_linear, repeat_disable;
uniform sampler2D actors : filter_linear, repeat_disable;
uniform float shaft;

const int STEPS = 16;
const float LONGEST = 21.0;

// A fixed 4 by 4 pattern of starting points. add.gdshader averages each block of 4 by 4, so the steps
// blend into smooth shadows that never flicker.
float start_at(vec2 pixel) {
	vec2 a = floor(pixel), b = floor(pixel * 0.5);
	return fract(b.x * 0.5 + b.y * b.y * 0.75) * 0.25 + fract(a.x * 0.5 + a.y * a.y * 0.75);
}

void fragment() {
	vec2 at = UV * SCREEN;
	vec2 pace = (sun - at) / float(STEPS);
	pace *= min(1.0, LONGEST / max(length(pace), 0.001));
	vec2 walk = at + pace * start_at(mod(floor(at), 4.0));
	float seen = 0.0;
	float total = 0.0;
	float weight = 1.0;
	for (int i = 0; i < STEPS; i++) {
		vec2 uv = walk / SCREEN;
		float inside = step(0.0, uv.x) * step(uv.x, 1.0) * step(0.0, uv.y) * step(uv.y, 1.0);
		float block = max(texture(scenery, uv).a, texture(actors, uv).a) * inside;
		seen += (1.0 - block) * weight;
		total += weight;
		weight *= 0.93;
		walk += pace;
	}
	float clear = seen / total;
	vec2 ray = at - sun;
	float away = length(ray);
	float density = 0.3 + 1.0 * banks(at * vec2(1.0, 0.8) + vec2(cam * 0.6, 0.0), clock * 0.05);
	density *= 0.45 + 1.1 * smoothstep(0.25, 0.8, beams(ray, clock * 0.05));
	// The disc itself keeps its markings, so the glow starts beyond it.
	float reach = exp(-away / 260.0) * mix(0.1, 1.0, smoothstep(40.0, 85.0, away));
	// Half of the air is behind the fighters and walls, which therefore stay dark and easy to see.
	float front = max(texture(actors, UV).a * 0.85, texture(scenery, UV).a * 0.45);
	COLOR = vec4(glow * shaft * density * reach * clear * clear * (1.0 - front), 1.0);
}
