shader_type canvas_item;
// The last touch on every picture of the opening story: bloom, colour, speed blur and impact frames.
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform float bloom = 0.5;
uniform float saturation = 1.0;
uniform vec3 tint = vec3(1.0);
uniform float vignette = 0.5;
uniform vec3 edge = vec3(0.01, 0.01, 0.05);
uniform float rush = 0.0;            // Blur that runs towards the focus.
uniform vec2 focus = vec2(0.5);
uniform float split = 0.0;           // How far red and blue come apart.
uniform float impact = 0.0;          // Above 0.5 the picture turns into two hard tones.
uniform vec3 dark = vec3(0.02, 0.01, 0.06);
uniform vec3 bright = vec3(1.0);
uniform float clock = 0.0;

vec3 look(vec2 at) {
	vec2 away = (at - 0.5) * split;
	return vec3(textureLod(screen, at + away, 0.0).r, textureLod(screen, at, 0.0).g, textureLod(screen, at - away, 0.0).b);
}

void fragment() {
	vec2 at = SCREEN_UV;
	vec3 color = look(at);
	if (rush > 0.0) {
		for (int i = 1; i < 8; i++)
			color += look(mix(at, focus, rush * float(i) / 8.0));
		color /= 8.0;
	}
	// The screen's own smaller copies make a wide, soft glow.
	vec3 glow = textureLod(screen, at, 3.0).rgb * 0.4 + textureLod(screen, at, 4.5).rgb * 0.35 + textureLod(screen, at, 6.0).rgb * 0.25;
	color += max(glow - 0.34, 0.0) * bloom;
	float grey = dot(color, vec3(0.3, 0.59, 0.11));
	color = mix(vec3(grey), color, saturation) * tint;
	if (impact > 0.5)
		color = mix(dark, bright, smoothstep(0.2, 0.24, grey));
	vec2 off = (UV - 0.5) * vec2(1.25, 1.1);
	color = mix(color, edge, vignette * smoothstep(0.28, 0.85, length(off)));
	float grain = fract(sin(dot(floor(at * 900.0) + floor(clock * 24.0) * 7.3, vec2(12.9898, 78.233))) * 43758.5453);
	COLOR = vec4(color + (grain - 0.5) * 0.018, 1.0);
}
