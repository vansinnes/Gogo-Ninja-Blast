shader_type canvas_item;
render_mode unshaded;

// Wind bends the top of each tuft. Gusts travel along the ground.
uniform float clock;

void vertex() {
	// A different phase for each tuft, steady while the camera moves.
	float place = float(INSTANCE_ID) * 11.0;
	float gust = 0.5 + 0.5 * sin(place * 0.018 + clock * 1.3);
	float sway = sin(place * 0.21 + clock * 4.2) * (0.5 + 1.6 * gust) - gust * 1.8;
	VERTEX.x += sway * step(1.0, VERTEX.y);
}
