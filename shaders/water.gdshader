shader_type canvas_item;
render_mode unshaded;
#include "scene.gdshaderinc"

// A pond seen from just above its surface. It mirrors everything drawn so far.
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear_mipmap;

const vec4 WAVES[4] = {vec4(0.045, 1.1, 1.7, 0.6), vec4(0.083, -1.7, 0.9, 0.7), vec4(0.021, 0.7, 2.1, 0.5), vec4(0.17, 2.6, 0.45, 0.5)};

// Gerstner waves: points move in circles, which makes sharp crests and wide troughs.
// Each wave is its frequency, speed, height and steepness. Returns height and slope.
vec2 gerstner(float x, float row) {
	float from = x;
	vec2 sum = vec2(0.0);
	for (int pass = 0; pass < 2; pass++) {
		float push = 0.0;
		sum = vec2(0.0);
		for (int i = 0; i < 4; i++) {
			vec4 w = WAVES[i];
			float phase = w.x * from + w.y * clock + row * (1.3 + float(i) * 1.9);
			push += w.w * w.z * cos(phase) * 1.6;
			sum += vec2(w.z * sin(phase), w.x * w.z * cos(phase));
		}
		from = x - push;
	}
	return sum;
}

void fragment() {
	vec2 at = UV * SCREEN;
	float line = water_line;
	float world = at.x + cam;
	if (line <= 0.0 || at.y < line - 6.0)
		discard;
	float crest = line + gerstner(world, 0.0).x * 0.7;
	if (at.y < crest)
		discard;
	float depth = at.y - crest;
	// Rows further down are nearer, so their waves are larger.
	float row = log(1.0 + depth * 0.35);
	vec2 wave = gerstner(world / (0.6 + depth * 0.028), row * 3.0);
	vec3 normal = normalize(vec3(-wave.y * 3.0, wave.x * 0.22, 1.0));

	// Planar reflection: the picture folded over the water line, pushed about by the waves.
	vec2 mirror = vec2(at.x + normal.x * (3.0 + depth * 0.5), line - 2.0 - depth * 2.6 + normal.y * (4.0 + depth * 0.4));
	// The window may have bars beside the picture, so the scale is measured.
	vec2 per = vec2(dFdx(SCREEN_UV.x) / dFdx(at.x), dFdy(SCREEN_UV.y) / dFdy(at.y));
	vec2 uv = SCREEN_UV + (mirror - at) * per;
	vec3 image = textureLod(screen, clamp(uv, 0.0, 1.0), 1.0 + depth * 0.03).rgb;

	float flat_view = clamp(0.82 - depth * 0.011, 0.34, 0.85);
	vec3 deep = haze * 0.34 + sky_light(normal) * haze * 0.14;
	vec3 color = mix(deep, image * 0.9 + glow * 0.02, flat_view);
	// Ripples of light below the surface.
	color += (glow * 0.6 + 0.08) * caustics(vec2(world * 0.8, depth * 3.2), clock * 0.8) * 0.16 * smoothstep(2.0, 18.0, depth);
	// The moon's glitter path, and bright crests.
	float path = exp(-pow((at.x - sun.x) / (26.0 + depth * 1.3), 2.0));
	float glint = smoothstep(0.55, 0.95, noise(vec2(floor(world * 0.5) * 0.22 + clock * 0.9, floor(at.y * 0.5) * 1.3 - clock * 0.6)) + wave.x * 0.12);
	color += glow * glint * (path * 0.8 + 0.1);
	color += (glow * 0.5 + 0.25) * smoothstep(1.6, 0.2, depth) * 0.6;
	// What stands in the water still shows faintly through it.
	COLOR = vec4(color, mix(0.8, 0.96, smoothstep(0.0, 14.0, depth)));
}
