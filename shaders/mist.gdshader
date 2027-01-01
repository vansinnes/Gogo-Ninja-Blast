shader_type canvas_item;
render_mode unshaded;
#include "noise.gdshaderinc"

// Mist that rolls through the streets in front of the walls. It stays below the roofs people stand on.
uniform float cam;
uniform float clock;
uniform sampler2D light : filter_linear;

void fragment() {
	vec2 at = UV * vec2(640.0, 360.0);
	float bank = banks(at + vec2(cam * 1.1, 0.0), clock * 0.06);
	float rise = smoothstep(300.0, 372.0, at.y + bank * 34.0 - 14.0);
	// Lanterns and windows colour the mist around them.
	vec3 shine = max(texture(light, UV).rgb - vec3(0.41, 0.42, 0.49), 0.0);
	COLOR = vec4(vec3(0.13, 0.22, 0.46) * (0.5 + 0.7 * bank) + shine * 0.75, rise * 0.55);
}
