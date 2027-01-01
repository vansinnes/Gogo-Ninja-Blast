shader_type canvas_item;
render_mode unshaded;
#include "scene.gdshaderinc"

// The painted scenery behind the play layer. Nearer parts scroll faster, with mist between them.
uniform sampler2D far_art : filter_nearest;
uniform sampler2D mid_art : filter_nearest;
uniform sampler2D near_art : filter_nearest;
uniform sampler2D trees_art : filter_nearest;
uniform vec2 far_from;
uniform vec2 far_size;
uniform vec2 far_pixel;
uniform float far_x;
uniform float span;
uniform int kind;
uniform float falls;

vec3 far_at(vec2 at, vec2 shift) {
	vec2 uv = clamp(vec2((at.x - far_x) / span, at.y / 360.0), 0.002, 0.998);
	return texture(far_art, far_from + uv * far_size + shift * far_pixel).rgb;
}

// Every other copy is mirrored, so the edges always meet.
vec4 strip(sampler2D art, vec2 at) {
	float x = at.x / 700.0;
	float odd = mod(floor(x), 2.0);
	x = mix(fract(x), 1.0 - fract(x), odd);
	return texture(art, vec2(clamp(x, 0.001, 0.999), at.y / 360.0));
}

// Lit windows stay bright and flicker a little, so the city keeps glowing in the dark.
vec3 windows(vec3 c, vec2 cell) {
	float lit = smoothstep(0.12, 0.45, c.r - c.b) * smoothstep(0.45, 0.8, c.r);
	return c * (1.0 + lit * (0.75 + 0.15 * sin(clock * 1.7 + hash(floor(cell / 18.0)) * 40.0)));
}

float mist_at(vec2 at, float pace, float lower) {
	return banks(at + vec2(cam * pace, lower), clock * (0.01 + pace * 0.15));
}

void fragment() {
	vec2 at = UV * SCREEN;
	vec2 pixel = floor(at);
	vec3 color = far_at(at, vec2(0.0));
	// Depth of field: the focus is on the play layer, so the distance is slightly soft.
	if (full) {
		vec3 soft = far_at(at, vec2(1.6, 0.6)) + far_at(at, vec2(-1.6, -0.6)) + far_at(at, vec2(0.6, -1.6))
			+ far_at(at, vec2(-0.6, 1.6)) + far_at(at, vec2(2.6, -2.6)) + far_at(at, vec2(-2.6, 2.6));
		color = mix(color, soft / 6.0, 0.72);
	}

	vec2 ray = pixel - sun;
	float away = length(ray);
	float peak = max(color.r, max(color.g, color.b));
	float dull = min(color.r, min(color.g, color.b));
	// Stars twinkle.
	if (kind < 2 && at.y < 180.0 && color.r > 0.4 && away > 70.0)
		color *= 0.7 + 0.5 * sin(clock * 2.0 + hash(floor(at / 3.0)) * 40.0);
	// Falling water runs down the cliffs.
	if (falls > 0.0) {
		float wet = smoothstep(0.55, 0.85, dull) * smoothstep(80.0, 130.0, at.y) * step(150.0, at.x - far_x);
		float run = noise(vec2(floor((at.x - far_x) * 0.5) * 0.9, floor(at.y * 0.5) * 0.11 - clock * 5.0));
		color += vec3(0.75, 0.95, 0.9) * wet * (run - 0.42) * 0.75;
	}
	// Subsurface scattering: light shines through leaves and clouds that stand before it.
	float leafy = smoothstep(0.22, 0.6, peak - dull) * smoothstep(0.25, 0.6, peak);
	color += color * glow * leafy * exp(-away / 130.0) * 0.8;

	// A wide halo, and faint shafts that turn slowly.
	float turn = atan(ray.y, ray.x);
	float rays = noise(vec2(turn * 7.0 + clock * 0.05, 1.0)) * noise(vec2(turn * 15.0 - clock * 0.08, 5.0));
	color += glow * exp(-away / 70.0) * 0.26;
	color += glow * rays * smoothstep(40.0, 90.0, away) * exp(-away / 230.0) * 0.5;

	float low = smoothstep(205.0, 310.0, at.y);
	color = mix(color, haze, low * (0.12 + 0.55 * mist_at(at, 0.05, 0.0)));
	if (kind == 0) {
		vec4 mid = strip(mid_art, at + vec2(cam * 0.07, 0.0));
		color = mix(color, mix(windows(mid.rgb, at + vec2(floor(cam * 0.07), 0.0)), haze * 0.75, 0.22), mid.a);
	}
	low = smoothstep(240.0, 345.0, at.y);
	color = mix(color, haze * 0.95, low * smoothstep(0.25, 0.85, mist_at(at, 0.12, 40.0)) * 0.7);
	if (kind == 0) {
		vec4 near = strip(near_art, at + vec2(cam * 0.19, -6.0));
		color = mix(color, windows(near.rgb, at + vec2(floor(cam * 0.19), 0.0)) * vec3(0.88, 0.9, 1.0), near.a);
	} else if (kind == 1 && at.y > 246.0) {
		// The tree line of Moon Gate Temple, a region of its sheet that repeats.
		vec2 uv = vec2(fract((at.x + cam * 0.28) / 612.0), min((at.y - 246.0) / 126.0, 0.99));
		vec4 tree = texture(trees_art, (vec2(0.0, 944.0) + uv * vec2(1020.0, 210.0)) / vec2(1100.0, 1498.0));
		color = mix(color, tree.rgb * 1.1, tree.a);
		color = mix(color, haze, smoothstep(290.0, 340.0, at.y) * mist_at(at, 0.3, 9.0) * 0.8);
	}
	// Keeps the whole backdrop quieter than the play layer.
	color = mix(vec3(dot(color, vec3(0.3, 0.55, 0.15))), color, 0.9);
	COLOR = vec4(color * mix(0.88, 0.74, smoothstep(190.0, 360.0, at.y)), 1.0);
}
