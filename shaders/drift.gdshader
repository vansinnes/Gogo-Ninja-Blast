shader_type particles;
#include "noise.gdshaderinc"

// Petals, leaves, ash, embers, sparks and spray. Each place is worked out from the stage clock and the
// camera alone, so they stop when the game stops, and a camera that jumps never leaves the air empty.
uniform vec2 camera;
uniform float clock;
uniform vec2 wind;
uniform float water_line;
// Two kinds share the air, as rows of the art. share is the part that the second one takes.
uniform int kind;
uniform int other;
uniform float share;
// How fast these slide past as the camera moves. Things far away are also dimmer.
uniform float depth;
uniform float strength;

// The air is a little larger than the screen. What leaves on one side comes back on the other.
const vec2 AIR = vec2(720.0, 420.0);
const vec2 MARGIN = vec2(40.0, 30.0);
const int ASH = 3;
const int EMBER = 4;
const int SPARK = 5;
const int SPRAY = 6;

float pick(float me, float salt) {
	return hash(vec2(me + salt * 0.317, salt * 0.7131 + me * 0.0731));
}

void start() {
	TRANSFORM = mat4(1.0);
}

void process() {
	float me = float(INDEX) * 0.731 + depth * 5.3 + 3.1;
	int row = pick(me, 1.0) < share ? other : kind;
	float speed = mix(0.7, 1.4, pick(me, 2.0));
	float time = clock + pick(me, 3.0) * 90.0;
	vec2 at;
	float frame;
	float alpha = strength;
	float shine = 0.0;
	if (row == SPRAY) {
		// Drops leap from the water line, fall back and end in a small ring.
		float life = mix(0.6, 1.1, pick(me, 4.0));
		float turn = floor(time / life);
		float age = fract(time / life);
		at.x = pick(me, turn + 5.0) * AIR.x + wind.x * age * life - camera.x * depth;
		frame = floor(age * 8.0);
		float leap = 50.0 * life * life * mix(0.3, 1.0, pick(me, turn + 6.0));
		float fall = min(age * 8.0 / 7.0, 1.0);
		at.y = water_line - leap * 4.0 * fall * (1.0 - fall);
		alpha *= 0.8;
		shine = 0.3;
	} else if (row == EMBER || row == SPARK) {
		// Sparks rise, weave and burn out, and then start again somewhere else.
		float life = mix(2.6, 5.5, pick(me, 4.0));
		float turn = floor(time / life);
		float age = fract(time / life);
		at = vec2(pick(me, turn + 5.0), mix(0.15, 1.0, pick(me, turn + 6.0))) * AIR;
		at += vec2(wind.x, -abs(wind.y) * 2.2 - 14.0) * speed * age * life;
		at.x += sin(time * 2.3) * 7.0 + sin(time * 5.1) * 2.0;
		at -= camera * depth;
		frame = floor(age * 8.0);
		alpha *= smoothstep(0.0, 0.08, age) * (0.72 + 0.28 * sin(time * 19.0));
		shine = 0.7;
	} else {
		// Leaves rock from side to side as they fall. They drop fastest at the end of each swing, edge on.
		float heavy = row == ASH ? 0.6 : 1.0;
		float beat = time * mix(1.3, 2.2, pick(me, 4.0)) / heavy;
		at = vec2(pick(me, 5.0), pick(me, 6.0)) * AIR + vec2(wind.x, abs(wind.y)) * speed * heavy * time;
		at += vec2(sin(beat) * 13.0 + sin(time * 0.6) * 18.0, cos(beat * 2.0) * 3.5) * heavy;
		at -= camera * depth;
		frame = mod(floor(beat * 8.0 / TAU + pick(me, 7.0) * 8.0), 8.0);
	}
	at.x = mod(at.x + MARGIN.x, AIR.x) - MARGIN.x;
	if (row != SPRAY)
		at.y = mod(at.y + MARGIN.y, AIR.y) - MARGIN.y;
	TRANSFORM[3].xyz = vec3(at, 0.0);
	CUSTOM = vec4(frame, float(row), alpha, shine);
}
