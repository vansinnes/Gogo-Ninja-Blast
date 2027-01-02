shader_type canvas_item;
// The ninja of the title. His scarf streams in the wind, he breathes, and light runs along his sword.
#include "title.gdshaderinc"
uniform float clock;
const vec2 CORNER = vec2(632.0, 40.0);
const vec2 SIZE = vec2(1040.0, 900.0);
const vec2 TIP = vec2(868.0, 906.0);
const vec2 GUARD = vec2(1272.0, 632.0);

void fragment() {
	vec2 p = CORNER + UV * SIZE;
	vec2 from = p;
	from.y += 1.5 * sin(clock * 1.5) * (1.0 - smoothstep(380.0, 620.0, p.y));
	// The tails move most at their ends. They stop where his shoulder and cape begin.
	float below = mix(276.0, 322.0, clamp((p.x - 1440.0) / 230.0, 0.0, 1.0));
	float tails = pow(clamp((p.x - 1325.0) / 347.0, 0.0, 1.0), 1.3) * (1.0 - smoothstep(below, below + 26.0, p.y));
	float wave = clock * 4.6 - p.x * 0.021;
	from.y += tails * (13.0 * sin(wave) + 4.0 * sin(wave * 1.9 + p.y * 0.02));
	from.x += tails * 5.0 * cos(wave * 0.8);
	float cape = smoothstep(1590.0, 1672.0, p.x) * smoothstep(below + 26.0, below + 90.0, p.y) * (1.0 - smoothstep(600.0, 690.0, p.y));
	from.y += cape * 6.0 * sin(clock * 3.1 - p.x * 0.02);
	vec4 c = texture(TEXTURE, (from - CORNER) / SIZE);
	// The moon's light on his edges swells and fades.
	float rim = clamp((min(c.g, c.b) - c.r - 0.25) * 2.5, 0.0, 1.0);
	c.rgb += vec3(0.1, 0.4, 0.4) * rim * (0.5 + 0.5 * sin(clock * 1.3 + p.x * 0.006));
	vec2 blade = normalize(GUARD - TIP);
	float along = dot(p - TIP, blade), side = abs(dot(p - TIP, vec2(-blade.y, blade.x)));
	float run = mod(clock - 1.2, 5.5) * 520.0;
	float gleam = exp(-pow((along - run) / 34.0, 2.0)) * (1.0 - smoothstep(12.0, 24.0, side)) * step(0.0, along) * step(along, 480.0);
	c.rgb += vec3(0.75, 0.92, 1.0) * gleam * smoothstep(0.12, 0.4, c.b);
	COLOR = c;
}
