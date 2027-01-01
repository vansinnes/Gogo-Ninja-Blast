shader_type canvas_item;
render_mode unshaded;
#include "scene.gdshaderinc"

// A pond seen from just above its surface. It mirrors everything drawn so far, in whole game pixels.
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear_mipmap;
// What stands in the water. Foam gathers along it.
uniform sampler2D scenery : hint_default_transparent, filter_nearest, repeat_disable;
uniform float falls;

// Each wave is its frequency across the screen and towards the viewer, its speed and its height.
const vec4 WAVES[4] = {vec4(0.052, 0.9, 1.25, 1.7), vec4(-0.093, 1.7, 1.67, 1.0), vec4(0.171, 2.9, 2.27, 0.5), vec4(-0.31, 4.3, 3.05, 0.25)};
// All the waves together have to stay below 1, or the crests would fold over themselves.
const float STEEP = 0.21;

// Gerstner waves: points move in circles, which makes sharp crests and wide troughs.
// Returns the height and the slopes across and towards the viewer.
vec3 gerstner(float x, float z) {
	float from = x;
	float rise, push, pinch;
	vec2 slope;
	// A point that is now at x started somewhere beside it. Three guesses find the place.
	for (int k = 0; k < 3; k++) {
		rise = 0.0;
		push = 0.0;
		pinch = 1.0;
		slope = vec2(0.0);
		for (int i = 0; i < 4; i++) {
			vec4 w = WAVES[i];
			float phase = w.x * from + w.y * z - w.z * clock;
			float s = sin(phase), c = cos(phase);
			rise += w.w * s;
			push += STEEP / w.x * c;
			pinch -= STEEP * s;
			slope += w.w * w.xy * c;
		}
		from = x - push;
	}
	return vec3(rise, slope / max(pinch, 0.45));
}

void fragment() {
	// The window may have bars beside the picture, so the scale of the screen texture is measured.
	vec2 per = vec2(dFdx(SCREEN_UV.x) / dFdx(UV.x), dFdy(SCREEN_UV.y) / dFdy(UV.y)) / SCREEN;
	vec2 at = floor(UV * SCREEN) + 0.5;
	if (water_line <= 0.0 || at.y < water_line - 4.0)
		discard;
	float world = floor(at.x + cam);
	float lap = at.y - floor(water_line - gerstner(world, 0.0).x);
	if (lap < 0.0)
		discard;

	// Rows further down are nearer, so their waves are larger and pass faster.
	float depth = max(at.y - water_line, 0.0);
	float near = 1.0 + depth * 0.035;
	float x = (at.x - 320.0) / near + cam;
	vec3 wave = gerstner(x, 10.0 * log(1.0 + depth * 0.06));

	// Planar reflection: the picture folded over the water line and pushed about by the waves. The fold
	// tightens with depth, so that the sky and the moon fit in as well.
	float row = max(depth + wave.z * 0.3, 0.0);
	vec2 mirror = vec2(at.x - wave.y * (5.0 + depth * 0.5), water_line - 1.0 - row * (1.8 + row * 0.2));
	vec2 origin = SCREEN_UV - UV * SCREEN * per;
	float texels = log2(max(per.x / SCREEN_PIXEL_SIZE.x, 1.0));
	vec3 image = textureLod(screen, origin + clamp(mirror, vec2(1.0), SCREEN - 1.0) * per, texels + depth * 0.04).rgb;
	// What is under water shows through, bent by the waves.
	vec2 bent = vec2(at.x + wave.y * 6.0, max(at.y, water_line));
	vec3 under = textureLod(screen, origin + clamp(bent, vec2(1.0), SCREEN - 1.0) * per, texels).rgb;

	float net = caustics(vec2(x, depth * 2.5), clock);
	vec3 color = haze * 0.38;
	color = mix(color, under * (haze + 0.35), 0.45 * exp(-depth * 0.06));
	color += (glow * 0.5 + 0.1) * net * 0.2 * smoothstep(1.0, 8.0, depth);
	// Fresnel: water that lies flat to the view mirrors, and waves that lean towards it show the deep.
	float mirrors = clamp(0.9 - depth * 0.006 - wave.z * 0.07, 0.35, 0.95);
	color = mix(color, image * mix(vec3(1.0), haze / max(haze.b, haze.g), 0.3), mirrors);

	// The moon's glitter path: short dashes that crowd together under it.
	float path = (at.x - sun.x) / (34.0 * near);
	path = exp(-path * path);
	float dash = noise(vec2(x * 0.17 + hash(vec2(at.y, 3.0)) * 50.0 + clock * 0.4, at.y * 5.3 + clock * 1.3));
	color += (glow * 0.8 + 0.2) * smoothstep(0.0, 0.1, dash - 0.84 + path * 0.42) * (0.25 + 0.65 * path);

	// Foam along stone and along the crests, and far more of it where waterfalls come down.
	float stands = max(texture(scenery, vec2(at.x - 2.0, water_line - 5.0) / SCREEN).a, texture(scenery, vec2(at.x + 2.0, water_line - 5.0) / SCREEN).a);
	float pale = 0.0;
	if (falls > 0.0) {
		vec3 above = textureLod(screen, origin + vec2(at.x, water_line - 26.0) * per, texels + 3.0).rgb;
		pale = falls * smoothstep(0.3, 0.42, min(above.r, min(above.g, above.b))) * (1.0 - stands);
	}
	float froth = noise(vec2(x * 0.22, depth * 0.9 - clock * 1.1)) * 0.6 + noise(vec2(x * 0.5 - clock, at.y * 1.7)) * 0.4;
	float foam = (0.3 + 0.35 * stands) * step(lap, 1.0) * (0.55 + 0.45 * step(0.45, froth)) + stands * 0.3 * step(lap, 2.0) * step(0.5, froth);
	foam = max(foam, step(0.95 - pale * 0.55 * exp(-depth * 0.04) - 0.14 * falls - 0.06 * max(wave.x, 0.0), froth) * (0.4 + 0.3 * pale));
	color = mix(color, glow * 0.45 + 0.5, foam);
	COLOR = vec4(color, 1.0);
}
