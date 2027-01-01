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

vec3 sky_light(vec3 normal) {
	return texture(environment, clamp(0.5 + normal.xy * vec2(0.45, 0.45), 0.06, 0.94)).rgb / environment_mean;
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
