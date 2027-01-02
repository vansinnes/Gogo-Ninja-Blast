shader_type canvas_item;
render_mode unshaded;
#include "scene.gdshaderinc"

// Mist that rolls in front of the walls. It stays below the ledges people stand on.
uniform sampler2D light : filter_linear;
// How far the scene is moved down because the camera is high. The mist stays on the ground.
uniform float drop = 0.0;

void fragment() {
	vec2 at = UV * SCREEN - vec2(0.0, drop);
	// Two sheets of mist at different depths slide past each other.
	float bank = banks(at + vec2(cam * 1.1, 0.0), clock * 0.06);
	if (full)
		bank = mix(bank, banks(at * vec2(1.5, 1.3) + vec2(cam * 1.9, 60.0), clock * -0.09), 0.45);
	bank = smoothstep(0.15, 0.8, bank);
	float rise = smoothstep(298.0, 374.0, at.y + bank * 40.0 - 16.0);
	// The sun or moon lights the mist below it, and lanterns and windows colour it around them.
	vec3 shine = texture(light, UV).rgb * 0.75 + glow * 0.16 * bank * exp(-abs(at.x - sun.x) / 170.0);
	float thick = water_line > 0.0 ? 0.25 : 0.58;
	COLOR = vec4(haze * (0.35 + 0.6 * bank) + shine, rise * thick);
}
