shader_type canvas_item;
render_mode unshaded;
#include "scene.gdshaderinc"

// Bloom, tone mapping, colour grading and a soft vignette over the finished scene.
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform vec3 lift;
uniform vec3 gain;
// The line of the Oni King's great cut, as a part of the height, and the seconds since it.
uniform float cut_line = 0.0;
uniform float cut_age = 9.0;

const vec3 EYE = vec3(0.3, 0.55, 0.15);

// How much a colour is a light. A strong blue or red counts for less than white, so the sky does not bloom.
float strength(vec3 c) {
	return mix(dot(c, EYE), max(c.r, max(c.g, c.b)), 0.4);
}

// The picture is stored in 8 bits. This opens its highlights up again, so bright things are far
// brighter than white paper while they are blurred and mapped.
vec3 expand(vec3 c) {
	return c * (1.0 + 0.42 * pow(strength(c), 4.0));
}

vec3 bright(vec2 uv, float level, float from) {
	vec3 c = textureLod(screen, uv, level).rgb;
	return expand(c) * smoothstep(from, from + 0.4, strength(c));
}

// Four reads hide the squares of the smallest copies of the picture.
vec3 wide(vec2 uv, vec2 pixel, float level, float from) {
	vec2 off = pixel * exp2(level) * 0.7;
	return (bright(uv + off, level, from) + bright(uv - off, level, from)
		+ bright(uv + vec2(off.x, -off.y), level, from) + bright(uv + vec2(-off.x, off.y), level, from)) * 0.25;
}

// The ACES film curve, as fitted by Krzysztof Narkowicz.
vec3 film(vec3 x) {
	return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
}

void fragment() {
	// The two halves of the picture slip apart along the cut, and ease back together.
	float slip = 7.0 * smoothstep(0.14, 0.2, cut_age) * (1.0 - smoothstep(0.34, 0.8, cut_age));
	float side = UV.y < cut_line ? 1.0 : -1.0;
	vec2 spot = SCREEN_UV + vec2(side * slip / 640.0 * dFdx(SCREEN_UV.x) / dFdx(UV.x), 0.0);
	vec3 color = expand(textureLod(screen, spot, 0.0).rgb);
	vec3 near = textureLod(screen, spot, 3.0).rgb;
	float inside = strength(near);
	vec3 bloom = expand(near) * smoothstep(0.5, 0.9, inside) * 0.3;
	if (full) {
		bloom += bright(spot, 2.0, 0.6) * 0.22 + wide(spot, SCREEN_PIXEL_SIZE, 4.0, 0.46) * 0.34
			+ wide(spot, SCREEN_PIXEL_SIZE, 5.0, 0.42) * 0.3 + wide(spot, SCREEN_PIXEL_SIZE, 6.0, 0.4) * 0.22;
	} else {
		bloom += bright(spot, 4.5, 0.46) * 0.5;
	}
	// Inside a wide light the bloom would wash out its markings, so it mostly falls around it. And like
	// an eye, the picture gets used to a bright place, so fighters stay dark and clear before the sun.
	float used = strength(textureLod(screen, spot, 6.5).rgb);
	color += bloom * 0.5 * (1.0 - 0.75 * smoothstep(0.45, 0.8, inside)) * (1.0 - 0.8 * smoothstep(0.38, 0.72, used));

	// The curve works mostly on the brightest channel, so strong colours keep their hue instead of going white.
	float peak = max(max(color.r, max(color.g, color.b)), 0.001);
	vec3 open = pow(color, vec3(2.2)) * 0.8;
	vec3 mapped = pow(film(open), vec3(1.0 / 2.2));
	float top = pow(film(vec3(pow(peak, 2.2) * 0.8)).r, 1.0 / 2.2);
	color = mix(color * top / peak, mapped, 0.3);

	// Shadows and highlights each lean towards the stage's own colours, and warm lights stay rich.
	color = lift + color * (gain - lift);
	float warm = smoothstep(0.1, 0.5, color.r - color.b);
	color = max(mix(vec3(dot(color, EYE)), color, 1.04 + 0.16 * warm), 0.0);
	float seam = abs(UV.y - cut_line) * 360.0;
	color += (vec3(1.0, 0.85, 0.8) * exp(-seam * 1.6) + vec3(0.8, 0.06, 0.16) * exp(-seam / 7.0) * 0.5) * slip / 7.0;
	vec2 edge = UV - 0.5;
	color *= 1.0 - dot(edge, edge) * 0.66;
	// A fixed pattern, too faint to see, that keeps dark skies from showing steps.
	color += (fract(52.98 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711, 0.00584)))) - 0.5) / 255.0;
	COLOR = vec4(color, 1.0);
}
