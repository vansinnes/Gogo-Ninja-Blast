#include "noise.gdshaderinc"

// Shared by every layer. Places are in game pixels, 640 by 360.
uniform vec2 sun;
uniform vec3 glow;
uniform vec3 haze;
uniform vec3 ambient;
uniform float cam;
uniform float clock;
uniform float water_line;
uniform bool full;
// How far the undead Oni King has turned the night green, from 0 to 1.
uniform float haunt = 0.0;
// The stage's sky shrunk to a few pixels: image-based light from every side.
uniform sampler2D environment : filter_linear, repeat_disable;
uniform float environment_mean;

const vec2 SCREEN = vec2(640.0, 360.0);

float luma(vec3 c) {
	return dot(c, vec3(0.3, 0.55, 0.15));
}

// Mostly the brightness of that side of the sky and only a hint of its colour. The full colour would
// dye everything blue or violet and hide the art's own reds and golds.
vec3 sky_light(vec3 normal) {
	vec3 sky = texture(environment, clamp(0.5 + normal.xy * 0.45, 0.06, 0.94)).rgb / environment_mean;
	float even = luma(sky);
	return mix(vec3(even), sky, 0.3) * clamp(even, 0.6, 1.5) / max(even, 0.01);
}

// Light bent by rippling water, as a soft net. Each step turns and shrinks a lattice of dots, and the
// light gathers on the lines that are far from every dot.
float caustics(vec2 p, float t) {
	const mat3 TURN = mat3(vec3(-2.0, 3.0, 1.0), vec3(-1.0, -2.0, 2.0), vec3(2.0, 1.0, 2.0));
	vec3 q = vec3(p * 0.024, t * 0.2);
	float gap = 1.0;
	for (int i = 0; i < 3; i++) {
		q = TURN * q * (0.5 - 0.1 * float(i));
		gap = min(gap, length(0.5 - fract(q)));
	}
	return min(pow(gap, 5.0) * 22.0, 1.6);
}
