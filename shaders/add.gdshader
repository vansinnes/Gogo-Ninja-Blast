shader_type canvas_item;
render_mode unshaded, blend_add;

uniform sampler2D picture : filter_linear, repeat_disable;

void fragment() {
	COLOR = vec4(texture(picture, UV).rgb, 1.0);
}
