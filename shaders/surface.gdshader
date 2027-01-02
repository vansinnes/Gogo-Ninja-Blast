shader_type canvas_item;
render_mode unshaded, blend_premul_alpha;
#include "scene.gdshaderinc"

// Lights the sprites like solid things. The pixel art has no depth of its own, so its brightness and
// outline are read as height, which gives normals, creases and edges. Light mostly changes how bright
// the art is and hardly its colour, so reds stay red and gold stays gold in every stage.
uniform sampler2D world : filter_nearest, repeat_disable;
uniform sampler2D actors : filter_linear, repeat_disable;
uniform sampler2D light : filter_linear, repeat_disable;
uniform sampler2D marks : filter_linear, repeat_disable;
uniform bool is_scenery = false;

float height(vec4 c) {
	return c.a * 0.55 + 0.9 * luma(c.rgb);
}

vec4 look_up(vec2 uv, vec2 move) {
	return texture(world, uv + move / SCREEN);
}

// Which way the outline falls off, and how much of the sprite lies around this spot.
vec3 outline(vec2 uv, float reach) {
	float l = look_up(uv, vec2(-reach, 0.0)).a, r = look_up(uv, vec2(reach, 0.0)).a;
	float u = look_up(uv, vec2(0.0, -reach)).a, d = look_up(uv, vec2(0.0, reach)).a;
	return vec3(l - r, u - d, (l + r + u + d) * 0.25);
}

void fragment() {
	vec4 here = texture(world, UV);
	if (here.a < 0.004)
		discard;
	vec2 at = UV * SCREEN;
	vec3 base = here.rgb;
	float solid = smoothstep(0.9, 1.0, here.a);

	// Materials, told apart by colour: steel, gold, or cloth, timber and stone.
	vec3 paint = here.rgb / here.a;
	float peak = max(paint.r, max(paint.g, paint.b));
	float spread = peak - min(paint.r, min(paint.g, paint.b));
	float steel = smoothstep(0.3, 0.15, spread) * smoothstep(0.35, 0.6, peak);
	float gold = smoothstep(0.35, 0.6, paint.r - paint.b) * smoothstep(0.3, 0.55, paint.g) * 0.7;
	float metal = is_scenery ? steel * 0.3 : max(steel, gold);
	float rough = mix(is_scenery ? 0.6 : 0.7, 0.42, metal);

	// Flames, blades, lit windows and everything see-through, such as slashes, beams and warnings,
	// shine by themselves. Strong reds mark danger, so they partly do too.
	float danger = smoothstep(0.35, 0.6, paint.r - max(paint.g, paint.b)) * smoothstep(0.6, 0.95, peak);
	float self = smoothstep(0.25, 0.6, paint.r - paint.b) * smoothstep(0.75, 0.98, peak) * smoothstep(0.25, 0.5, paint.g);
	self = max(max(self, danger * 0.6), max(smoothstep(0.85, 1.0, peak - spread * 0.5), 1.0 - solid));

	// So does ghost fire.
	self = max(self, haunt * smoothstep(0.2, 0.42, paint.g - max(paint.r, paint.b)) * smoothstep(0.5, 0.8, peak));

	// Bloom pales a pure red to pink, so it starts out deeper.
	base *= mix(vec3(1.0), vec3(1.0, 0.55, 0.65), danger);

	// Worn surfaces: grime, rain streaks and damp moss, fixed to the walls.
	if (is_scenery) {
		vec2 place = floor(vec2(at.x + cam, at.y));
		float stain = noise(vec2(place.x * 0.14, place.y * 0.018)) * 0.6 + noise(place * 0.05) * 0.4;
		// Walls are also a little greyer than the art, so that they stay behind the fighters.
		base = mix(mix(vec3(luma(base)), base, 0.74) * (0.68 + 0.4 * stain), base, self);
		vec4 mark = texture(marks, UV);
		float ground = smoothstep(0.05, 0.25, here.a) * (1.0 - self);
		base = mix(base, mark.rgb / max(mark.a, 0.01) * (0.65 + 0.5 * dot(here.rgb, vec3(0.6))), mark.a * 0.85 * ground);
	}

	// Normal mapping: fine detail from neighbouring pixels, and a round body from the outline.
	vec4 l = look_up(UV, vec2(-1.0, 0.0)), r = look_up(UV, vec2(1.0, 0.0));
	vec4 u = look_up(UV, vec2(0.0, -1.0)), d = look_up(UV, vec2(0.0, 1.0));
	vec3 form = outline(UV, 3.5);
	vec2 slope = vec2(height(l) - height(r), height(u) - height(d)) * 0.8 + form.xy * 0.6;
	if (full && !is_scenery)
		slope += outline(UV, 8.5).xy * 0.45;
	vec3 normal = normalize(vec3(slope, 1.0));

	// Ambient occlusion: creases are darker than what surrounds them.
	float around = (height(l) + height(r) + height(u) + height(d)) * 0.25;
	float open = 1.0 - clamp((around - height(here)) * 0.9, 0.0, 0.35);

	// Near the sun or moon the direction fades out instead of spinning round.
	vec2 toward = (sun - at) / max(length(sun - at), 50.0);
	vec3 to_sun = normalize(vec3((sun - at) / 260.0, 0.75));

	// Soft shadows of the fighters on the walls and roofs, wider the further they fall, and a
	// closer one right under their feet.
	float shade = 1.0;
	if (is_scenery) {
		float cast = 0.0;
		int steps = full ? 4 : 2;
		for (int i = 1; i <= steps; i++) {
			float far = float(i) * (full ? 4.2 : 7.0);
			vec2 side = vec2(toward.y, -toward.x) * far * 0.3;
			vec2 back = at + toward * far;
			cast += texture(actors, (back + side) / SCREEN).a + texture(actors, (back - side) / SCREEN).a;
		}
		shade = 1.0 - 0.6 * smoothstep(0.0, 0.85, cast / float(steps * 2));
		float touch = texture(actors, (at - vec2(0.0, 5.0)) / SCREEN).a;
		if (full)
			touch = (touch + texture(actors, (at - vec2(5.0, 6.0)) / SCREEN).a + texture(actors, (at - vec2(-5.0, 6.0)) / SCREEN).a) / 3.0;
		open *= 1.0 - 0.5 * touch;
	}

	// The light of lanterns, windows and blasts. It comes from where the light map gets brighter.
	vec3 lamp = texture(light, UV).rgb * 2.0;
	vec2 climb = vec2(luma(texture(light, UV + vec2(6.0, 0.0) / SCREEN).rgb), luma(texture(light, UV + vec2(0.0, 6.0) / SCREEN).rgb));
	vec3 to_lamp = normalize(vec3((climb - luma(lamp) * 0.5) * 11.0, 0.5));

	// Light from the sky around the scene, then from the moon or sun. Flat parts keep the brightness
	// they were painted with, and only what turns towards or away from the light changes.
	vec3 moon = mix(vec3(luma(glow)), glow, 0.55);
	float turned = dot(normal, to_sun) - to_sun.z;
	vec3 shine = ambient * mix(vec3(1.0), sky_light(normal), 0.35) * open;
	shine *= (is_scenery ? 0.84 : 1.0) * (1.0 + turned * 0.75) * mix(0.55, 1.0, shade);
	shine += moon * max(turned, 0.0) * 0.4 * shade;
	shine += mix(vec3(luma(lamp)), lamp, 0.7) * (0.25 + 0.6 * max(dot(normal, to_lamp), 0.0)) * open;
	// Strong colours keep their own hue.
	shine = mix(shine, vec3(luma(shine)), spread * 0.7);
	vec3 color = base * mix(shine, vec3(1.0), self);

	// Dark cloth and timber would swallow all of that, so a little light also lies on top of them.
	float matte = (1.0 - self) * open * here.a * (1.0 - 0.8 * smoothstep(0.3, 0.7, spread));
	color += lamp * (is_scenery ? 0.26 : 0.07) * matte;
	color += moon * max(turned, 0.0) * (is_scenery ? 0.03 : 0.1) * matte * shade;

	// Highlights, sharper on smoother materials.
	vec3 half_sun = normalize(to_sun + vec3(0.0, 0.0, 1.0));
	vec3 half_lamp = normalize(to_lamp + vec3(0.0, 0.0, 1.0));
	float tight = 2.0 / (rough * rough * rough * rough) - 2.0;
	vec3 gloss = moon * pow(max(dot(normal, half_sun), 0.0), tight) * shade
		+ lamp * pow(max(dot(normal, half_lamp), 0.0), tight) * 0.6;
	color += mix(vec3(0.04), base, metal) * gloss * (0.3 + 0.25 / rough) * matte;
	// A glint runs along blades and stars.
	if (!is_scenery)
		color += vec3(0.5) * steel * solid * pow(0.5 + 0.5 * sin(dot(floor(at), vec2(0.11, 0.07)) - clock * 2.6), 24.0);

	// Subsurface scattering: cloth, paper and leaves are thin, and glow when lit from behind.
	float thin = (1.0 - form.z) * smoothstep(0.2, 0.5, spread) * (1.0 - metal) * (1.0 - self);
	color += base * (vec3(luma(moon)) * 0.3 + lamp * 0.4) * thin;

	// Fresnel rim light: the outline catches the sky on the side the light comes from.
	float edge = 1.0 - look_up(UV, toward * 1.2).a;
	float fresnel = pow(1.0 - normal.z, 1.5) * max(dot(normal.xy, toward), 0.0);
	color += mix(moon, glow, 0.5) * (edge * (is_scenery ? 0.3 : 0.62) + fresnel * (is_scenery ? 0.12 : 0.3)) * matte * solid * shade;

	// Light thrown up from the water plays over the stone above it.
	if (is_scenery && water_line > 0.0) {
		float near_water = smoothstep(50.0, 0.0, water_line - at.y) * step(at.y, water_line + 4.0);
		color += (glow * 0.5 + 0.1) * caustics(vec2(at.x + cam, at.y * 1.4), clock * 0.9) * near_water * 0.16 * open * here.a;
	}
	// See-through reds are warnings of an attack. They cover more, to stand out on a red or pink sky.
	COLOR = vec4(color, here.a) * mix(1.0, min(1.5, 1.0 / here.a), danger * (1.0 - solid));
}
