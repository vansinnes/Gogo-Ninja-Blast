shader_type canvas_item;
// The city of the title. Its windows glow and flicker, and mist drifts through the streets.
#include "title.gdshaderinc"
uniform float clock;
uniform sampler2D soft : filter_linear_mipmap, repeat_disable;

float warmth(vec3 c) {
	return clamp((c.r - c.b) * 2.2, 0.0, 1.0);
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec2 p = UV * vec2(ART_WIDTH, 370.0);
	vec2 house = floor(p / vec2(46.0, 24.0));
	float flicker = 1.0 + 0.22 * sin(clock * (1.0 + 2.0 * hash(house)) + 30.0 * hash(house + 4.0));
	float lit = warmth(c.rgb);
	c.rgb *= 1.0 + lit * 0.4 * flicker;
	vec3 glow = textureLod(soft, UV, 4.5).rgb + textureLod(soft, UV, 6.0).rgb;
	c.rgb += vec3(1.0, 0.42, 0.1) * max(glow.r - glow.b * 0.42, 0.0) * 0.55 * flicker;
	float low = smoothstep(90.0, 260.0, p.y) * (1.0 - 0.5 * smoothstep(300.0, 370.0, p.y));
	float mist = noise(vec2(p.x * 0.006 + clock * 0.045, p.y * 0.022)) * 0.6 + noise(vec2(p.x * 0.017 - clock * 0.03, p.y * 0.05 + 7.0)) * 0.4;
	c.rgb = mix(c.rgb, vec3(0.13, 0.38, 0.86), smoothstep(0.42, 0.85, mist) * low * 0.5);
	COLOR = c;
}
