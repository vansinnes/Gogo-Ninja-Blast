shader_type canvas_item;
// The night sky of the title: its colours, twinkling stars, a shooting star and the light of the moon.
#include "title.gdshaderinc"
uniform float clock;
uniform vec2 moon_shift;

vec3 star_field(vec2 p, float cell, float share, float size) {
	vec2 id = floor(p / cell);
	float luck = hash(id + cell);
	if (luck > share) {
		return vec3(0.0);
	}
	vec2 at = (id + 0.2 + 0.6 * vec2(hash(id + 3.1), hash(id + 7.7))) * cell;
	float pick = hash(id + 11.3);
	float radius = size * (0.55 + pick * 0.6);
	float soft = max(fwidth(p.x), 0.5);
	float dot_shape = 1.0 - smoothstep(radius - soft, radius + soft, length(p - at));
	float twinkle = 0.62 + 0.38 * sin(clock * (0.8 + pick * 2.4) + pick * 40.0);
	// The brightest few have thin rays.
	vec2 away = abs(p - at);
	float rays = pick > 0.86 ? max(0.0, 1.0 - (away.x + away.y * 9.0) / 11.0) + max(0.0, 1.0 - (away.y + away.x * 9.0) / 11.0) : 0.0;
	return mix(vec3(0.55, 0.75, 1.0), vec3(1.0), pick) * (dot_shape + rays * 0.8) * twinkle;
}

void fragment() {
	vec2 p = UV * vec2(ART_WIDTH, 941.0);
	float h = p.y;
	vec3 sky = mix(vec3(0.006, 0.02, 0.15), vec3(0.01, 0.04, 0.24), smoothstep(120.0, 560.0, h));
	sky = mix(sky, vec3(0.03, 0.12, 0.42), smoothstep(520.0, 760.0, h));
	vec2 ray = p - MOON - moon_shift;
	float away = length(ray) - MOON_RADIUS;
	float pulse = 1.0 + 0.07 * sin(clock * 0.9);
	float high = 1.0 - smoothstep(420.0, 620.0, h);
	sky += (star_field(p, 46.0, 0.3, 1.5) + star_field(p + 17.0, 93.0, 0.3, 2.3)) * high * smoothstep(0.0, 120.0, away);
	// Moonlight: a tight rim, a wide haze, and beams that turn slowly.
	float near = exp(-max(away, 0.0) / 26.0), wide = exp(-max(away, 0.0) / 190.0);
	sky += vec3(0.12, 0.62, 0.9) * near * 0.55 * pulse;
	sky += vec3(0.02, 0.22, 0.5) * wide * 0.75 * pulse;
	sky += vec3(0.05, 0.34, 0.62) * beams(ray, clock * 0.05) * wide * 0.5;
	// A shooting star every eleven seconds.
	float turn = floor(clock / 11.0), age = fract(clock / 11.0) * 11.0 - 4.0;
	if (age > 0.0 && age < 0.9) {
		vec2 from = vec2(120.0 + 560.0 * hash(vec2(turn, 2.0)), 20.0 + 90.0 * hash(vec2(turn, 5.0)));
		vec2 toward = normalize(vec2(1.0, 0.34));
		vec2 rel = p - from - toward * age * 620.0;
		float along = dot(rel, -toward), side = abs(dot(rel, vec2(-toward.y, toward.x)));
		float tail = (1.0 - smoothstep(0.0, 170.0, along)) * step(0.0, along);
		sky += vec3(0.75, 0.92, 1.0) * tail * (1.0 - smoothstep(0.4, 2.0 - along * 0.006, side)) * sin(age / 0.9 * PI);
	}
	COLOR = vec4(sky + (hash(FRAGCOORD.xy) - 0.5) / 255.0, 1.0);
}
