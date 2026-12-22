shader_type spatial;
// Jelly for the slimes (2026-12-22). First version: clear glass with a hard rim and a sticker-like glint; user in the
// training ground: 'they look put into the world'. Now painted like the rest: gummy body with soft brush patches,
// darker and richer below, lit warm from above, light shining through, dark where it touches the ground.
render_mode blend_mix, depth_draw_always, cull_back, diffuse_burley, specular_schlick_ggx;

uniform vec3 light : source_color = vec3(0.66, 0.67, 0.70);
uniform vec3 dark : source_color = vec3(0.28, 0.28, 0.30);
uniform float body = 0.40;      // how much of the own colour covers what lies behind
uniform float bend = 0.05;      // how far the background is shifted
uniform float middle = 6.4;     // height of the middle of the body (0 for the drops)
uniform float tall = 12.8;      // height of the resting body
uniform vec3 sun = vec3(0.384, -0.743, -0.548);   // direction the sunlight travels (main.gd)
uniform float fade = 1.0;       // 0 = gone (the skin tears)
uniform float flash = 0.0;      // white blink when hit
uniform sampler2D screen : hint_screen_texture, filter_linear_mipmap, repeat_disable;

varying vec3 ball;      // direction from the middle of the body
varying vec3 real;      // surface direction, also right for a drop pressed flat into a puddle
varying vec3 spot;      // place on the body, for the brush

float hash(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float noise(vec3 p) {
	vec3 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
			mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	real = transpose(inverse(mat3(MODELVIEW_MATRIX))) * NORMAL;
	ball = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz - (MODELVIEW_MATRIX * vec4(0.0, middle, 0.0, 1.0)).xyz;
	spot = VERTEX;
}

void fragment() {
	vec3 n = normalize(real);
	NORMAL = n;
	float edge = 1.0 - clamp(dot(n, VIEW), 0.0, 1.0);
	// strokes lie along the body like on the village's roofs and rocks: long sideways, short upwards
	float brush = 0.65 * noise(spot * vec3(0.22, 0.62, 0.22) + 3.0) + 0.35 * noise(spot * vec3(0.55, 1.5, 0.55));
	float h = middle > 0.0 ? clamp(spot.y / tall, 0.0, 1.3) : 0.6;
	vec2 off = vec2(n.x, -n.y) * bend * edge / max(-VERTEX.z * 0.12, 0.2);
	off.x *= VIEWPORT_SIZE.y / VIEWPORT_SIZE.x;
	vec3 behind = textureLod(screen, SCREEN_UV - off + (brush - 0.5) * 0.010, 1.6).rgb;
	vec3 around = textureLod(screen, SCREEN_UV + vec2(0.0, 0.015), 5.0).rgb;      // the ground's own colour, thrown back from below
	// Where the sun has gone through, light gathers at the far side: seen on the near skin and, through the body, on the back one.
	vec3 beam = normalize((VIEW_MATRIX * vec4(sun, 0.0)).xyz);
	vec3 near = normalize(ball);
	vec3 back = normalize(near - 2.0 * dot(near, VIEW) * VIEW);
	float glow = pow(clamp(dot(near, beam) * 0.5 + 0.5, 0.0, 1.0), 5.0) + pow(clamp(dot(back, beam) * 0.5 + 0.5, 0.0, 1.0), 5.0);
	glow *= 0.75 + 0.5 * brush;
	float depth = clamp(h * 0.55 + (brush - 0.5) * 0.45 + 0.10 + glow * 0.55, 0.0, 1.0);
	vec3 own = mix(mix(dark, light, 0.30), light, depth);
	own += light * vec3(1.0, 0.92, 0.70) * glow * 0.30;                                      // warm light inside
	float line = smoothstep(0.42, 0.92, edge + (brush - 0.5) * 0.14);
	own = mix(own, dark, line * 0.62);
	own = mix(own, around * 1.1, 0.22 * (1.0 - smoothstep(0.02, 0.25, h)));
	float touch = middle > 0.0 ? mix(0.62, 1.0, smoothstep(0.0, 0.20, h)) : 1.0;            // dark where it sits on the ground
	float cover = clamp(mix(body, 0.90, line) + 0.14 * (1.0 - smoothstep(0.0, 0.4, h)) + (brush - 0.5) * 0.22, 0.0, 0.95);
	vec3 soft = normalize(n + 1.1 * near);
	vec2 g = soft.xy - vec2(-0.38, 0.56);
	g = mat2(vec2(0.80, -0.60), vec2(0.60, 0.80)) * g;
	float glint = smoothstep(1.05, 0.40, length(g / vec2(0.30, 0.13)) + (noise(spot * 0.8) - 0.5) * 0.35) * 0.80;
	glint = max(glint, flash);
	vec3 white = vec3(1.0, 0.965, 0.88);
	vec3 through = behind * mix(vec3(1.0), light * 1.25, 0.70) * (1.0 - cover) * (1.0 - glint) * touch;
	ALBEDO = mix(own * cover * touch, white, glint) * fade;
	EMISSION = mix(textureLod(screen, SCREEN_UV, 0.0).rgb, through + own * glow * 0.16 * (1.0 - glint) + white * 0.26 * glint, fade);
	ROUGHNESS = 0.36 + 0.25 * brush;
	SPECULAR = 0.35 * fade;
	ALPHA = 1.0;
}
