shader_type canvas_item;
render_mode unshaded;
#include "scene.gdshaderinc"

// The painted scenery behind the play layer. Nearer parts scroll faster, with mist between them.
uniform sampler2D far_art : filter_linear;
uniform sampler2D mid_art : filter_nearest;
uniform sampler2D near_art : filter_nearest;
uniform sampler2D trees_art : filter_nearest;
uniform vec2 far_from;
uniform vec2 far_size;
uniform vec2 far_pixel;
uniform float far_x;
uniform float span;
uniform int kind;
uniform float falls;
// How far the sky, the middle and the near layer are moved down because the camera is high.
uniform vec3 sink = vec3(0.0);
// How far the sky has darkened for the Oni King's great attacks, from 0 to 1.
uniform float gloom = 0.0;
// How bright lightning makes the sky, from 0 to 1, and where it is.
uniform float flash = 0.0;
uniform float flash_x = 320.0;

// How wide the moon, sun or eclipse of each stage is, from its middle to its rim, in pixels of the art.
const float DISC[5] = float[5](55.5, 69.0, 0.0, 52.0, 82.0);
// Where water falls in the Jade Falls art: left, right, top, bottom.
const vec4 FALLS[8] = vec4[8](vec4(338.0, 370.0, 178.0, 262.0), vec4(416.0, 449.0, 176.0, 262.0),
	vec4(501.0, 520.0, 154.0, 276.0), vec4(504.0, 538.0, 279.0, 364.0), vec4(574.0, 712.0, 124.0, 384.0),
	vec4(730.0, 782.0, 223.0, 332.0), vec4(306.0, 336.0, 332.0, 388.0), vec4(424.0, 460.0, 371.0, 416.0));

vec2 far_place(vec2 at) {
	// Above the painted sky it is mirrored, so it never ends in an edge.
	return far_from + clamp(vec2((at.x - far_x) / span, abs(at.y - sink.x) / 360.0), 0.003, 0.997) * far_size;
}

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

float mist_at(vec2 at, float pace, float lower) {
	return banks(at + vec2(cam * pace, lower), clock * (0.01 + pace * 0.15));
}

float brightest(vec3 c) {
	return max(c.r, max(c.g, c.b));
}

void fragment() {
	vec2 at = UV * SCREEN;
	vec2 ray = at - sun;
	float away = length(ray);
	// The same ray in pixels of the art, where the disc of the sun or moon is round.
	float reach = length(ray * far_size / far_pixel / vec2(span, 360.0));
	float rim = DISC[kind];

	// Hot air shimmers around the low sun of Ember Keep.
	vec2 seen = at;
	if (kind == 3)
		seen.x += sin(floor(at.y) * 0.55 + clock * 3.0) * 0.9 * exp(-away / 90.0) * smoothstep(sun.y - 30.0, sun.y + 20.0, at.y);
	vec2 place = far_place(seen);
	vec3 sharp = texture(far_art, (floor(place / far_pixel) + 0.5) * far_pixel).rgb;
	vec3 color = sharp;
	// Clouds and hills in front of the disc are not part of it. The clouds before a moon stay dull.
	float disc = smoothstep(rim + 1.0, rim - 1.0, reach) * (kind == 4 ? 1.0 : smoothstep(0.66, 0.75, sharp.g));
	float veil = 1.0 - max(disc, kind < 2 ? 0.85 * smoothstep(rim - 1.0, rim - 4.0, reach) : 0.0);
	// Depth of field: the focus is on the play layer, so the distance is softly blurred in a round spot.
	if (full) {
		vec2 a = vec2(1.3, 0.0) * far_pixel.x, b = vec2(0.0, 1.3) * far_pixel.y;
		vec2 c = vec2(1.9, 1.9) * far_pixel, d = vec2(1.9, -1.9) * far_pixel;
		vec3 ring_a = texture(far_art, place + c).rgb, ring_b = texture(far_art, place - c).rgb;
		vec3 ring_c = texture(far_art, place + d).rgb, ring_d = texture(far_art, place - d).rgb;
		vec3 soft = (sharp + texture(far_art, place + a).rgb + texture(far_art, place - a).rgb + texture(far_art, place + b).rgb
			+ texture(far_art, place - b).rgb + ring_a + ring_b + ring_c + ring_d) / 9.0;
		color = mix(sharp, soft, 0.8 - 0.55 * disc);
		// A small bright point in a dark sky is a star. It stays sharp, and twinkles.
		if (kind < 2 && at.y < 170.0) {
			float around = max(max(brightest(ring_a), brightest(ring_b)), max(brightest(ring_c), brightest(ring_d)));
			float star = smoothstep(0.1, 0.3, brightest(sharp) - around) * smoothstep(0.62, 0.5, around)
				* step(sharp.r, sharp.b) * step(rim + 12.0, reach);
			color = mix(color, sharp * (1.15 + 0.5 * sin(clock * 2.0 + hash(floor(place / far_pixel / 5.0)) * 40.0)), star);
		}
	}

	// Falling water runs down the cliffs in thin bright threads.
	if (falls > 0.0) {
		vec2 spot = floor((place - far_from) / far_pixel);
		float wet = 0.0;
		for (int i = 0; i < 8; i++) {
			vec4 fall = FALLS[i];
			wet = max(wet, step(fall.x, spot.x) * step(spot.x, fall.y) * step(fall.z, spot.y) * smoothstep(fall.w, fall.w - 26.0, spot.y));
		}
		wet *= smoothstep(0.28, 0.55, sharp.r);
		float thread = floor(spot.x / 3.0);
		float pace = 2.6 + hash(vec2(thread, 3.0));
		float run = noise(vec2(thread * 7.0, spot.y * 0.03 - clock * pace)) * 0.65
			+ noise(vec2(spot.x * 5.0 + 90.0, spot.y * 0.07 - clock * pace * 2.3)) * 0.35;
		vec3 water = sharp * mix(vec3(0.42, 0.74, 0.74), vec3(1.0, 1.06, 1.06), smoothstep(0.2, 0.75, run));
		color = mix(color, water, wet * falls);
	}
	if (kind < 3)
		color = windows(color, at - vec2(far_x, 0.0));

	float peak = brightest(color);
	float dull = min(color.r, min(color.g, color.b));
	// Moonlit blue is greyer than paint, which leaves the strong colours to the play layer.
	float blue = max(0.0, color.b - max(color.r, color.g));
	color += blue * vec3(0.16, 0.1, -0.2);
	// Subsurface scattering: light shines through leaves and clouds that stand before it.
	float leafy = smoothstep(0.22, 0.6, peak - dull) * smoothstep(0.25, 0.6, peak);
	color += color * glow * leafy * exp(-away / 130.0) * (kind == 3 ? 0.3 : 0.8) * veil;

	// A halo that hugs the disc, and faint beams that turn slowly.
	float outside = max(reach - rim, 0.0);
	float fan = beams(ray, clock * 0.05);
	color += glow * (exp(-outside / 26.0) * 0.3 + exp(-outside / 90.0) * 0.14) * veil;
	color += glow * smoothstep(0.45, 0.85, fan) * veil * exp(-outside / 200.0) * 0.34;
	if (kind == 4) {
		// The corona of the eclipse: a white-hot rim, and tongues of fire that lick outwards.
		vec2 toward = ray / max(away, 0.001);
		float tongue = noise(toward * 7.0 + vec2(0.0, clock * 0.35) - toward * outside * 0.03) * 0.6
			+ noise(toward * 17.0 - toward * (clock * 0.9 + outside * 0.05) + 30.0) * 0.4;
		float flame = exp(-outside / (10.0 + 70.0 * tongue * tongue)) * (1.0 - disc);
		color += vec3(1.0, 0.22, 0.42) * flame * (0.25 + 1.1 * tongue);
		color += vec3(1.0, 0.72, 0.7) * exp(-abs(reach - rim) / 3.2) * (0.55 + 0.5 * tongue);
	} else {
		// The moon and the sun are balls: their edge turns away. Their markings stand out a little more.
		float ball = reach / max(rim, 1.0);
		vec3 face = ((color - 0.8) * 1.15 + 0.84) * vec3(0.93, 1.0, 1.04);
		face *= 1.03 - 0.1 * ball * ball * ball;
		color = mix(color, kind == 3 ? vec3(1.0, 0.97, 0.66 - 0.3 * ball) * (0.3 + 0.75 * sharp.g) : face, disc);
	}

	// Lightning shines through the clouds from behind, mostly around the bolt. The city before them stays dark.
	if (flash > 0.0) {
		float cloud = smoothstep(0.38, 0.72, banks(at * vec2(0.9, 2.2) + vec2(cam * 0.05, 400.0), clock * 0.02));
		float near_bolt = exp(-abs(at.x - flash_x) / 160.0);
		float above = smoothstep(300.0, 90.0, at.y);
		// It follows the clouds of the art and never covers all of it, so the sky never turns white.
		float shine = (0.06 + 0.5 * cloud + 0.5 * smoothstep(0.15, 0.6, luma(color))) * (0.24 + 0.76 * near_bolt) * above;
		color = mix(color, max(color, vec3(0.7, 0.85, 1.0)), shine * flash);
	}

	float low = smoothstep(205.0, 310.0, at.y - sink.y);
	color = mix(color, haze, low * (0.1 + 0.6 * smoothstep(0.2, 0.8, mist_at(at, 0.05, -sink.y))));
	if (kind == 0) {
		vec4 mid = strip(mid_art, at + vec2(cam * 0.07, -sink.y));
		color = mix(color, mix(windows(mid.rgb, at + vec2(floor(cam * 0.07), -floor(sink.y))), haze * 0.75, 0.22), mid.a);
	}
	low = smoothstep(240.0, 345.0, at.y - sink.z);
	color = mix(color, haze * 0.95, low * smoothstep(0.25, 0.85, mist_at(at, 0.12, 40.0 - sink.z)) * 0.7);
	if (kind == 0) {
		vec4 near = strip(near_art, at + vec2(cam * 0.19, -6.0 - sink.z));
		color = mix(color, windows(near.rgb, at + vec2(floor(cam * 0.19), -floor(sink.z))) * vec3(0.88, 0.9, 1.0), near.a);
	} else if (kind == 1 && at.y - sink.z > 246.0) {
		// The tree line of Moon Gate Temple, a region of its sheet that repeats.
		vec2 uv = vec2(fract((at.x + cam * 0.28) / 612.0), min((at.y - sink.z - 246.0) / 126.0, 0.99));
		vec4 tree = texture(trees_art, (vec2(0.0, 944.0) + uv * vec2(1020.0, 210.0)) / vec2(1100.0, 1498.0));
		color = mix(color, tree.rgb * 1.1, tree.a);
		color = mix(color, haze, smoothstep(290.0, 340.0, at.y - sink.z) * mist_at(at, 0.3, 9.0 - sink.z) * 0.8);
	}
	// Keeps the whole backdrop quieter than the play layer, except for its light.
	color = mix(vec3(dot(color, vec3(0.3, 0.55, 0.15))), color, 0.9);
	// Everything but the eclipse sinks into a deep red night.
	float lit = exp(-outside / 16.0) * step(1.0, rim);
	vec3 night = vec3(0.5, 0.13, 0.2) * dot(color, vec3(0.3, 0.55, 0.15));
	color = mix(color, mix(night, color * vec3(1.15, 0.8, 0.8), lit), gloom * 0.9);
	// A haunted graveyard: what was pink burns green, and the rest is darker and greyer.
	vec3 grave = vec3(color.r * 0.1 + color.g * 0.5, color.r * 0.8 + color.g * 0.1, color.b * 0.3 + color.r * 0.16);
	color = mix(color, mix(vec3(luma(grave)), grave, 0.72 + 0.28 * lit) * (0.56 + 0.44 * lit), haunt);
	float quiet = mix(0.88, 0.74, smoothstep(190.0, 360.0, at.y - sink.y));
	COLOR = vec4(color * mix(quiet, 1.0, exp(-outside / 18.0) * step(1.0, rim)), 1.0);
}
