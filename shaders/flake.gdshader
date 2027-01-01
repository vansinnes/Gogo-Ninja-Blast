shader_type canvas_item;
render_mode unshaded, blend_premul_alpha;

// Shows one cell of the particle art. Embers and sparks add light, and leaves cover what is behind them.
const vec2 CELLS = vec2(8.0, 7.0);

// The light around an ember, a spark and a drop of spray, which are the last rows of the art.
const float GLOWING = 4.0;
const vec3 HALOS[3] = vec3[3](vec3(1.0, 0.4, 0.08), vec3(0.62, 0.28, 1.0), vec3(0.1, 0.2, 0.2));

varying flat vec2 show;
varying flat vec3 halo;
varying vec2 cell;

void vertex() {
	VERTEX /= CELLS;
	cell = UV;
	halo = INSTANCE_CUSTOM.y < GLOWING ? vec3(0.0) : HALOS[int(INSTANCE_CUSTOM.y - GLOWING)];
	UV = (UV + INSTANCE_CUSTOM.xy) / CELLS;
	show = INSTANCE_CUSTOM.zw;
}

void fragment() {
	vec4 art = texture(TEXTURE, UV);
	float cover = art.a * show.x;
	float near = max(0.0, 1.0 - length(cell - 0.5) * 2.0);
	COLOR = vec4(art.rgb * cover * (1.0 + show.y * 0.3) + halo * near * near * show.x * 0.85, cover * (1.0 - show.y));
}
