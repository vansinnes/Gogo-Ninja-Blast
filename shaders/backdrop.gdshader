shader_type canvas_item;
render_mode unshaded;
#include "noise.gdshaderinc"

// Three layers of city that scroll at different speeds, with mist between them.
uniform sampler2D far_art : filter_nearest;
uniform sampler2D mid_art : filter_nearest;
uniform sampler2D near_art : filter_nearest;
uniform float far_x;
uniform float cam;
uniform float clock;
uniform vec2 moon;

// Every other copy is mirrored, so the edges always meet.
vec4 strip(sampler2D art, vec2 at) {
	float x = at.x / 700.0;
	float odd = mod(floor(x), 2.0);
	x = mix(fract(x), 1.0 - fract(x), odd);
	return texture(art, vec2(clamp(x, 0.001, 0.999), at.y / 360.0));
}

// Lit windows stay bright and flicker a little, so the city keeps glowing in the dark.
vec3 windows(vec3 c, vec2 cell) {
	float lit = smoothstep(0.12, 0.45, c.r - c.b) * smoothstep(0.45, 0.8, c.r);
	return c * (1.0 + lit * (0.75 + 0.15 * sin(clock * 1.7 + hash(floor(cell / 18.0)) * 40.0)));
}

void fragment() {
	vec2 at = UV * vec2(640.0, 360.0);
	vec2 pixel = floor(at);
	vec3 color = texture(far_art, vec2((at.x - far_x) / 700.0, UV.y)).rgb;
	// Stars twinkle.
	if (at.y < 190.0 && color.r > 0.45 && distance(at, moon) > 60.0)
		color *= 0.7 + 0.5 * sin(clock * 2.0 + hash(floor(at / 3.0)) * 40.0);

	// Moonlight: a wide halo and faint shafts that turn slowly.
	vec2 ray = pixel - moon;
	float away = length(ray);
	float turn = atan(ray.y, ray.x);
	float shafts = noise(vec2(turn * 7.0 + clock * 0.05, 1.0)) * noise(vec2(turn * 15.0 - clock * 0.08, 5.0));
	color += vec3(0.1, 0.42, 0.55) * exp(-away / 70.0) * 0.4;
	color += vec3(0.25, 0.55, 0.75) * shafts * smoothstep(40.0, 90.0, away) * exp(-away / 230.0) * 0.55;

	vec3 haze = vec3(0.17, 0.29, 0.6);
	float low = smoothstep(215.0, 300.0, at.y);
	color = mix(color, haze, low * (0.18 + 0.5 * banks(at + vec2(cam * 0.05, 0.0), clock * 0.02)));

	vec4 mid = strip(mid_art, at + vec2(cam * 0.07, 0.0));
	color = mix(color, mix(windows(mid.rgb, at + vec2(floor(cam * 0.07), 0.0)), haze * 0.75, 0.22), mid.a);
	low = smoothstep(250.0, 345.0, at.y);
	color = mix(color, haze * 0.9, low * smoothstep(0.25, 0.85, banks(at + vec2(cam * 0.12, 40.0), clock * 0.03)) * 0.75);

	vec4 near = strip(near_art, at + vec2(cam * 0.19, -6.0));
	color = mix(color, windows(near.rgb, at + vec2(floor(cam * 0.19), 0.0)) * vec3(0.88, 0.9, 1.0), near.a);
	// Keeps the whole backdrop quieter than the play layer.
	color = mix(vec3(dot(color, vec3(0.3, 0.55, 0.15))), color, 0.88);
	COLOR = vec4(color * mix(0.88, 0.72, smoothstep(190.0, 360.0, at.y)), 1.0);
}
