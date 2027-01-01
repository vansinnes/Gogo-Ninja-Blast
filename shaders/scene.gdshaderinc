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

// Bright lines of light bent by rippling water.
float caustics(vec2 p, float t) {
	p *= 0.07;
	float sum = 0.0;
	vec2 q = p;
	for (int i = 0; i < 3; i++) {
		q = p + vec2(cos(t - q.x) + sin(t + q.y * 1.3), sin(t - q.y) + cos(t * 0.8 + q.x * 1.2));
		sum += 1.0 / (0.12 + 3.0 * abs(sin(q.x * 1.3) * cos(q.y * 1.1)));
	}
	return clamp(pow(sum / 9.0, 2.0), 0.0, 1.6);
}
