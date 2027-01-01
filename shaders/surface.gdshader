shader_type canvas_item;
render_mode unshaded, blend_premul_alpha;
#include "scene.gdshaderinc"

// Lights the sprites like solid things. The pixel art has no depth of its own, so its brightness and
// outline are read as height, which gives normals, creases and edges.
uniform sampler2D world : filter_nearest, repeat_disable;
uniform sampler2D actors : filter_linear, repeat_disable;
uniform sampler2D light : filter_linear, repeat_disable;
uniform sampler2D marks : filter_linear, repeat_disable;
uniform bool is_scenery = false;

float height(vec4 c) {
	return c.a * (0.55 + 0.9 * dot(c.rgb, vec3(0.35, 0.45, 0.2)));
}

vec4 look_up(vec2 uv, vec2 move) {
	return texture(world, uv + move / SCREEN);
}

void fragment() {
	vec4 here = texture(world, UV);
	if (here.a < 0.004)
		discard;
	vec2 at = UV * SCREEN;
	vec3 base = here.rgb;
	float solid = smoothstep(0.9, 1.0, here.a);

	// Worn surfaces: grime, rain streaks and damp moss, fixed to the walls.
	if (is_scenery) {
		vec2 place = floor(vec2(at.x + cam, at.y));
		float stain = noise(vec2(place.x * 0.14, place.y * 0.018)) * 0.6 + noise(place * 0.05) * 0.4;
		base *= 0.82 + 0.34 * stain;
		vec4 mark = texture(marks, UV);
		float ground = smoothstep(0.05, 0.25, here.a);
		base = mix(base, mark.rgb / max(mark.a, 0.01) * (0.75 + 0.5 * dot(here.rgb, vec3(0.6))), mark.a * 0.85 * ground);
	}

	// Normal mapping: fine detail from neighbouring pixels, and a round edge from the outline.
	vec4 l = look_up(UV, vec2(-1.0, 0.0)), r = look_up(UV, vec2(1.0, 0.0));
	vec4 u = look_up(UV, vec2(0.0, -1.0)), d = look_up(UV, vec2(0.0, 1.0));
	float l4 = look_up(UV, vec2(-3.5, 0.0)).a, r4 = look_up(UV, vec2(3.5, 0.0)).a;
	float u4 = look_up(UV, vec2(0.0, -3.5)).a, d4 = look_up(UV, vec2(0.0, 3.5)).a;
	vec2 slope = vec2(height(r) - height(l), height(d) - height(u)) * 0.9 + vec2(r4 - l4, d4 - u4) * 0.75;
	vec3 normal = normalize(vec3(-slope, 1.0));
	float cover = (l4 + r4 + u4 + d4) * 0.25;

	// Ambient occlusion: creases are darker than what surrounds them.
	float around = (height(l) + height(r) + height(u) + height(d)) * 0.25;
	float open = 1.0 - clamp((around - height(here)) * 1.1, 0.0, 0.45);

	// Materials, told apart by colour: steel, gold, or cloth, timber and stone.
	float peak = max(here.r, max(here.g, here.b));
	float spread = peak - min(here.r, min(here.g, here.b));
	float steel = smoothstep(0.3, 0.12, spread) * smoothstep(0.35, 0.6, peak);
	float gold = smoothstep(0.35, 0.6, here.r - here.b) * smoothstep(0.3, 0.55, here.g) * 0.7;
	float metal = is_scenery ? steel * 0.3 : max(steel, gold);
	float rough = mix(is_scenery ? 0.52 : 0.7, 0.26, metal);

	vec3 to_sun = normalize(vec3((sun - at) / 260.0, 0.75));
	vec2 toward = normalize(sun - at);

	// Soft shadows of the fighters on the walls and roofs, wider the further they fall.
	float shade = 1.0;
	if (is_scenery) {
		float touch = 0.0;
		float cast = 0.0;
		for (int i = 1; i <= 5; i++) {
			float far = float(i) * 3.4;
			vec2 side = vec2(toward.y, -toward.x) * far * 0.32;
			vec2 back = at + toward * far;
			cast += texture(actors, (back + side) / SCREEN).a + texture(actors, (back - side) / SCREEN).a;
			if (full || i < 3)
				touch += texture(actors, (at + vec2((float(i) - 3.0) * 4.5, -6.0)) / SCREEN).a;
		}
		shade = 1.0 - 0.62 * smoothstep(0.0, 7.0, cast);
		open *= 1.0 - 0.09 * touch;
	}

	// Light from the sky around the scene, from the moon or sun, and from lanterns and blasts.
	vec3 shine = ambient * mix(vec3(0.84), sky_light(normal), 0.3) * open;
	float facing = max(dot(normal, to_sun), 0.0) - 0.62;
	shine *= 1.0 + facing * 0.5;
	shine += glow * max(facing, 0.0) * 0.55 * shade;
	shine *= mix(0.72, 1.0, shade);
	vec3 lamp = texture(light, UV).rgb * 2.0;
	vec3 weigh = vec3(0.4);
	vec2 climb = vec2(dot(texture(light, UV + vec2(7.0, 0.0) / SCREEN).rgb - texture(light, UV - vec2(7.0, 0.0) / SCREEN).rgb, weigh),
		dot(texture(light, UV + vec2(0.0, 7.0) / SCREEN).rgb - texture(light, UV - vec2(0.0, 7.0) / SCREEN).rgb, weigh));
	vec3 to_lamp = normalize(vec3(climb * 9.0, 0.5));
	shine += lamp * (0.45 + 0.75 * max(dot(normal, to_lamp), 0.0)) * mix(0.7, 1.0, open);

	// Flames, blades and lit windows shine by themselves.
	float warm = smoothstep(0.25, 0.6, here.r - here.b) * smoothstep(0.55, 0.9, peak);
	float self = max(warm, smoothstep(0.82, 1.0, peak)) * (is_scenery ? 1.0 : 0.8);
	vec3 color = base * mix(shine, vec3(1.08), self);
	// Light also catches on dark timber, which would otherwise stay black.
	color += lamp * (is_scenery ? 0.16 : 0.07) * here.a * (1.0 - self) * open;

	// Highlights, sharper on smoother materials.
	vec3 half_sun = normalize(to_sun + vec3(0.0, 0.0, 1.0));
	vec3 half_lamp = normalize(to_lamp + vec3(0.0, 0.0, 1.0));
	float tight = 2.0 / (rough * rough * rough * rough) - 2.0;
	vec3 tint = mix(vec3(0.05), base, metal);
	vec3 gloss = glow * pow(max(dot(normal, half_sun), 0.0), tight) * shade
		+ lamp * pow(max(dot(normal, half_lamp), 0.0), tight) * 0.6;
	color += tint * gloss * (0.6 + 0.25 / rough) * solid;

	// Subsurface scattering: cloth, paper and leaves are thin, and glow when lit from behind.
	float thin = (1.0 - cover) * smoothstep(0.2, 0.5, spread) * (1.0 - metal);
	color += base * (glow * 0.5 + lamp) * thin * 0.55;

	// Fresnel rim light: surfaces that turn away from view catch the sky on the side it comes from.
	float edge = 1.0 - look_up(UV, toward * 1.1).a;
	edge += 0.5 * (1.0 - look_up(UV, toward * 2.2).a);
	float fresnel = pow(1.0 - normal.z, 1.5) * max(dot(normal.xy, toward), 0.0);
	color += glow * (edge * 0.52 + fresnel * 0.8) * solid * (1.0 - self) * shade;

	// Light thrown up from the water plays over the stone above it.
	if (is_scenery && water_line > 0.0) {
		float near_water = smoothstep(80.0, 0.0, water_line - at.y) * step(at.y, water_line + 4.0);
		color += (glow * 0.5 + 0.1) * caustics(vec2(at.x + cam, at.y * 1.4), clock * 0.9) * near_water * 0.3 * here.a;
	}
	COLOR = vec4(color, here.a);
}
