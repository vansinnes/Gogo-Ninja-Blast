shader_type canvas_item;
// A word of the logo. A band of light crosses it now and then, and flash makes it white for a moment.
uniform float clock;
uniform float flash;
varying vec4 tint;

void vertex() {
	tint = COLOR;
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float across = UV.x - UV.y * 0.16 + 0.1;
	float band = mod(clock, 5.5) * 1.5 - 0.3;
	float shine = 1.0 - smoothstep(0.035, 0.05, abs(across - band));
	shine += 0.6 * (1.0 - smoothstep(0.008, 0.016, abs(across - band + 0.085)));
	float bright = smoothstep(0.3, 0.6, max(c.r, c.g));
	c.rgb = mix(c.rgb, vec3(1.0), clamp(shine, 0.0, 1.0) * bright * 0.75);
	c.rgb = mix(c.rgb, vec3(1.0), flash);
	COLOR = c * tint;
}
