shader_type canvas_item;
render_mode unshaded;
#include "scene.gdshaderinc"

// Mist that rolls in front of the walls. It stays below the ledges people stand on.
uniform sampler2D light : filter_linear;

void fragment() {
	vec2 at = UV * SCREEN;
	float bank = banks(at + vec2(cam * 1.1, 0.0), clock * 0.06);
	float rise = smoothstep(300.0, 372.0, at.y + bank * 34.0 - 14.0);
	// Lanterns and windows colour the mist around them.
	vec3 shine = texture(light, UV).rgb;
	float thick = water_line > 0.0 ? 0.25 : 0.55;
	COLOR = vec4(haze * 0.78 * (0.5 + 0.7 * bank) + shine * 0.75, rise * thick);
}
