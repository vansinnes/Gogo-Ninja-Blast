// Gusts roll along the ground with the wind. 0 is calm and 1 is the height of a gust.
float gust(float x, float time, float way) {
	float roll = sin(x * 0.013 - way * time * 1.7) * 0.6 + sin(x * 0.0051 - way * time * 0.9 + 1.7) * 0.4;
	return smoothstep(-0.6, 0.9, roll);
}
