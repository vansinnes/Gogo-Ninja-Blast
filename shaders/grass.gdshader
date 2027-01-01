shader_type canvas_item;
render_mode unshaded;
#include "wind.gdshaderinc"

// Wind bends each tuft from its root. Gusts travel along the ground, so neighbours bow one after another.
uniform float clock;
uniform vec2 wind;
// The colour of flowers and seed heads, which the art marks in green.
uniform vec3 bloom;

// The art holds this many kinds of tuft side by side.
const float KINDS = 8.0;
// Most stems reach this far up the 16 pixels of the art, so the wind is at full strength there.
const float REACH = 9.0 / 16.0;

varying vec3 tint;

void vertex() {
	tint = COLOR.rgb;
	// Each instance carries its kind, its place in the stage, and which way it faces.
	float place = INSTANCE_CUSTOM.y;
	float up = pow((1.0 - UV.y) / REACH, 1.5);
	UV.x = (INSTANCE_CUSTOM.x + (INSTANCE_CUSTOM.z > 0.5 ? 1.0 - UV.x : UV.x)) / KINDS;
	float way = sign(wind.x);
	float push = gust(place, clock, way);
	float flutter = sin(clock * 7.0 + place * 0.37) * (0.4 + 0.9 * push) + sin(clock * 2.1 + place * 0.9);
	float bend = way * push * (2.0 + abs(wind.x) * 0.13) + flutter;
	// A bent stem is no longer than a straight one, so the tip also comes down.
	VERTEX.x += bend * up;
	VERTEX.y -= bend * bend * 0.05 * up;
}

void fragment() {
	vec4 art = texture(TEXTURE, UV);
	COLOR = vec4(mix(tint, bloom, art.g) * art.r, art.a);
}
