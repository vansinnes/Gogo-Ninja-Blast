shader_type canvas_item;
render_mode unshaded;

// Bloom, colour grading and a soft vignette over the finished scene.
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear_mipmap;

vec3 bright(vec2 uv, float level) {
	vec3 c = textureLod(screen, uv, level).rgb;
	return c * smoothstep(0.42, 1.0, max(c.r, max(c.g, c.b)));
}

void fragment() {
	vec3 color = textureLod(screen, SCREEN_UV, 0.0).rgb;
	vec3 bloom = bright(SCREEN_UV, 2.0) * 0.3 + bright(SCREEN_UV, 3.0) * 0.3
		+ bright(SCREEN_UV, 4.0) * 0.28 + bright(SCREEN_UV, 5.0) * 0.22;
	color = 1.0 - (1.0 - min(color, 1.0)) * (1.0 - min(bloom * 0.6, 1.0));
	float grey = dot(color, vec3(0.3, 0.55, 0.15));
	color = mix(vec3(grey), color, 1.1);
	color = mix(color, color * color * (3.0 - 2.0 * color), 0.38);
	vec2 edge = UV - 0.5;
	color *= 1.0 - dot(edge, edge) * 0.8;
	COLOR = vec4(color, 1.0);
}
