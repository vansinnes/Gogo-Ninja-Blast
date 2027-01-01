shader_type canvas_item;
render_mode unshaded;
#include "scene.gdshaderinc"

// Bloom, tone mapping, colour grading and a soft vignette over the finished scene.
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform vec3 lift;
uniform vec3 gain;

// The picture is stored in 8 bits. This opens its highlights up again, so bright things are far
// brighter than white paper while they are blurred and mapped.
vec3 expand(vec3 c) {
	float peak = max(c.r, max(c.g, c.b));
	return c * (1.0 + 0.4 * pow(peak, 6.0));
}

vec3 bright(vec2 uv, float level) {
	vec3 c = textureLod(screen, uv, level).rgb;
	return expand(c) * smoothstep(0.45, 1.0, max(c.r, max(c.g, c.b)));
}

// The ACES film curve, as fitted by Krzysztof Narkowicz.
float film(float x) {
	return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
}

void fragment() {
	vec3 color = textureLod(screen, SCREEN_UV, 0.0).rgb;
	vec2 edge = UV - 0.5;
	// Depth of field: the corners fall slightly out of focus.
	if (full)
		color = mix(color, textureLod(screen, SCREEN_UV, 1.6).rgb, smoothstep(0.3, 0.62, dot(edge, edge) * 1.3));
	color = expand(color);
	color += (bright(SCREEN_UV, 2.0) * 0.3 + bright(SCREEN_UV, 3.0) * 0.3
		+ bright(SCREEN_UV, 4.0) * 0.28 + bright(SCREEN_UV, 5.0) * 0.22) * 0.3;
	// The curve works on the brightest channel, so strong colours keep their hue instead of going white.
	float peak = max(max(color.r, max(color.g, color.b)), 0.001);
	float mapped = pow(film(pow(peak, 2.2) * 0.8), 1.0 / 2.2);
	color *= mapped / peak;
	color = mix(color, vec3(mapped), 0.35 * smoothstep(1.1, 2.2, peak));
	// Shadows and highlights each lean towards the stage's own colours.
	color = lift + color * (gain - lift);
	color = mix(vec3(dot(color, vec3(0.3, 0.55, 0.15))), color, 1.06);
	color *= 1.0 - dot(edge, edge) * 0.72;
	COLOR = vec4(color, 1.0);
}
