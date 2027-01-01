float hash(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
		mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

// Soft drifting banks, wider than they are tall. Snapped to game pixels to suit the art.
float banks(vec2 p, float drift) {
	p = floor(p);
	float a = noise(vec2(p.x * 0.011 + drift, p.y * 0.035));
	float b = noise(vec2(p.x * 0.027 - drift * 0.6, p.y * 0.08 + 7.0));
	return a * 0.65 + b * 0.35;
}

// Beams that fan out from a light and turn slowly. Read on a circle, so they have no seam.
float beams(vec2 ray, float t) {
	float away = max(length(ray), 0.001);
	vec2 toward = ray / away;
	float fan = noise(toward * 5.0 + vec2(t, 20.0)) * 0.55 + noise(toward * 13.0 + vec2(40.0, -t * 1.6)) * 0.45;
	return fan * smoothstep(0.0, 30.0, away);
}
