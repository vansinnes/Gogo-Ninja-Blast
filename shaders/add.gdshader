shader_type canvas_item;
render_mode unshaded, blend_add;

uniform sampler2D picture : filter_linear, repeat_disable;

// Lays the small picture of the light over the scene. Four reads between pixels average a block of
// 4 by 4, the size of the pattern in shafts.gdshader.
void fragment() {
	vec2 off = 1.0 / vec2(textureSize(picture, 0));
	vec3 sum = texture(picture, UV + off).rgb + texture(picture, UV - off).rgb
		+ texture(picture, UV + vec2(off.x, -off.y)).rgb + texture(picture, UV + vec2(-off.x, off.y)).rgb;
	COLOR = vec4(sum * 0.25, 1.0);
}
