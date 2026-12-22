shader_type spatial;
// Clear jelly for the slimes (2026-12-22): the drawing is only an outline, a glint and the line of the
// contact patch, the ground shows through. The glint sits at the upper left of the picture like in the
// original, from every camera direction. Colours = the two palette colours of each slime type.
render_mode blend_mix, depth_draw_always, cull_back, diffuse_burley, specular_schlick_ggx;

uniform vec3 light : source_color = vec3(0.66, 0.67, 0.70);
uniform vec3 dark : source_color = vec3(0.28, 0.28, 0.30);
uniform float body = 0.34;      // how much of the own colour covers what lies behind
uniform float bend = 0.055;     // how far the background is shifted
uniform float middle = 6.4;    // height of the middle of the body (0 for the drops)
uniform float fade = 1.0;       // 0 = gone (the skin tears)
uniform float flash = 0.0;      // white blink when hit
uniform sampler2D screen : hint_screen_texture, filter_linear_mipmap, repeat_disable;

varying vec3 ball;      // direction from the middle of the body
varying vec3 real;      // surface direction, also right for a drop pressed flat into a puddle

void vertex() {
	real = transpose(inverse(mat3(MODELVIEW_MATRIX))) * NORMAL;
	ball = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz - (MODELVIEW_MATRIX * vec4(0.0, middle, 0.0, 1.0)).xyz;
}

void fragment() {
	vec3 n = normalize(real);
	NORMAL = n;
	float edge = 1.0 - clamp(dot(n, VIEW), 0.0, 1.0);
	vec2 off = vec2(n.x, -n.y) * bend * edge / max(-VERTEX.z * 0.12, 0.2);
	off.x *= VIEWPORT_SIZE.y / VIEWPORT_SIZE.x;
	vec3 behind = textureLod(screen, SCREEN_UV - off, 1.0).rgb;
	vec3 tint = mix(vec3(1.0), light * 1.25, 0.55);
	// Thicker towards the rim: first the dark line, then the lighter skin outside, as drawn.
	float line = smoothstep(0.42, 0.72, edge);
	float skin = smoothstep(0.74, 0.92, edge);
	float cover = mix(body, 0.88, line);
	vec3 own = mix(mix(light, dark, line * 0.85), light, skin);
	// Half the real surface, half a ball: flat slopes of the crawl would pull the glint into a long stripe.
	vec3 soft = normalize(n + 1.1 * normalize(ball));
	vec2 g = soft.xy - vec2(-0.40, 0.56);
	g = mat2(vec2(0.80, -0.60), vec2(0.60, 0.80)) * g;
	float glint = smoothstep(1.0, 0.72, length(g / vec2(0.31, 0.125)));
	vec3 lit = mix(own * cover, vec3(0.95), max(glint, flash));
	vec3 through = behind * tint * (1.0 - cover) * (1.0 - glint) * (1.0 - flash) + vec3(0.42) * max(glint, flash) + light * 0.05;
	ALBEDO = lit * fade;
	EMISSION = mix(textureLod(screen, SCREEN_UV, 0.0).rgb, through, fade);
	ROUGHNESS = 0.24;
	SPECULAR = 0.3 * fade;
	ALPHA = 1.0;
}
