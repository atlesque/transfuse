// Draws the drops Blood has placed as one liquid. Every drop adds a soft bump to a height field;
// where the bumps pile up there is blood, and the field's slope is its surface. Tone comes from a
// living pattern of cells: dark blood shows them as separate dots, bright blood as solid gloss.
export const CELL = 32

const SPLAT_VERTEX = `#version 300 es
layout(location=0) in vec4 place; // centre, radius
layout(location=1) in vec4 kind;  // tone, light, wet
uniform vec2 size; uniform vec3 stage; uniform float texel;
out vec2 at; flat out vec4 give;
// Keep these in step with studio/liquid.blood.
const float EYE = 4.2, BODY_REACH = .2, BODY_DEEP = .0125, BODY_FULL = .09;
void main() {
  at = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2. - 1.;
  float scale = stage.z * EYE / (EYE - place.z), wet = kind.z;
  float reach = mix(place.w * 1.85, BODY_REACH, wet) * scale;
  // A drop smaller than a texel would flicker, so it fades instead of shrinking further.
  float wide = max(reach, texel * 1.5);
  float full = mix(1., BODY_FULL, wet) * min(1., reach / wide);
  give = vec4(mix(place.w * 2.2, BODY_DEEP, wet), full, full * kind.x, full * wet);
  vec2 p = vec2(stage.x + place.x * scale, stage.y - place.y * scale) + at * wide;
  gl_Position = vec4(p.x / size.x * 2. - 1., 1. - p.y / size.y * 2., 0., 1.);
}`

const SPLAT_FRAGMENT = `#version 300 es
precision highp float; in vec2 at; flat in vec4 give; out vec4 sum;
void main() { float k = max(0., 1. - dot(at, at)); sum = give * k * k; }`

const QUAD = `#version 300 es
out vec2 uv;
void main() { uv = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(uv * 2. - 1., 0., 1.); }`

const PRINT = `#version 300 es
precision highp float; in vec2 uv; out vec4 color;
uniform sampler2D field; uniform vec2 size, texel; uniform vec3 stage; uniform float time, zoom;
const vec3 PAGE = vec3(.047, .043, .045), BONE = vec3(.965, .94, .895);
vec2 hash2(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
float hash(vec2 p) { return hash2(p).x; }

// Thickness that ends steeply at the outline.
float surface(vec2 at, float lod) { vec2 f = textureLod(field, at, lod).xy; return f.y > .5 ? f.x * sqrt(1. - .5 / f.y) : 0.; }

float lamp(vec3 r, vec3 centre, vec3 spread) { vec3 d = (r - centre) / spread; return exp(-dot(d, d)); }

// How red and how white a surface facing n is. Keep in step with \`light\` in studio/liquid.blood.
vec2 light(vec3 n, float tone) {
  float edge = 1. - n.z, key = max(0., dot(n, vec3(-.42, .74, .52)));
  vec3 r = vec3(2. * n.z * n.xy, 2. * n.z * n.z - 1.);
  float window = 1.5 * lamp(r, vec3(-.42, .78, .46), vec3(.44, .13, .7));
  float strip = .75 * lamp(r, vec3(.62, -.62, .20), vec3(.34, .10, .6));
  float crown = edge * max(n.y, 0.) * 1.15;
  float red = .08 + key * key * .34 + edge * edge * 1.1 + max(-n.y, 0.) * edge * edge * 1.3;
  return vec2(red, max(window + strip + crown * crown * 1.6, smoothstep(.2, .9, tone) * (.56 + key * .72)));
}

// Distance to the nearest cell of a crowd that keeps jostling, and that cell's own number.
vec2 crowd(vec2 p) {
  vec2 home = floor(p), best = vec2(9., 0.);
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
    vec2 c = home + vec2(x, y), h = hash2(c);
    vec2 d = c + .5 + .34 * sin(h * 6.283 + time * (.5 + h.yx * .9)) - p;
    float far = dot(d, d);
    if (far < best.x) best = vec2(far, h.x);
  }
  return vec2(sqrt(best.x), best.y);
}

// Small square stars on their own grid, drifting slower the farther they are.
float stars(vec2 p, float cell, float rare, float speed) {
  p.x += time * speed;
  vec2 c = floor(p / cell), h = hash2(c + cell);
  vec2 spot = floor(h * (cell - 4.)), d = floor(p - c * cell) - spot;
  float on = step(rare, hash(c * 1.7 + 9.)) * step(0., min(d.x, d.y)) * step(max(d.x, d.y), 1.);
  return on * (.35 + .65 * h.y) * (.75 + .25 * sin(time * (1. + h.x * 2.) + h.y * 40.));
}

void main() {
  vec2 p = vec2(uv.x, 1. - uv.y) * size;
  vec4 f = texture(field, uv);

  // ---- The dark, with a halo printed in dots around the blood.
  vec3 back = PAGE + vec3(.72, .70, .66) * (stars(p, 46., .62, 1.2) + .55 * stars(p + 400., 27., .72, .5));
  float glow = 0.;
  for (int i = 0; i < 4; i++) {
    vec2 o = (vec2(i & 1, i >> 1) - .5) * texel;
    glow += textureLod(field, uv + o * 48., 5.5).x * .4 + textureLod(field, uv + o * 130., 7.).x * .5;
  }
  vec2 grid = mat2(.8, .6, -.6, .8) * p / 6.5;
  float ring = length(fract(grid) - .5), reach = sqrt(clamp(glow, 0., 1.)) * .5;
  back += vec3(.42, .02, .06) * smoothstep(.09, -.09, ring - reach) * smoothstep(.05, .3, reach) * .55;

  float soft = max(fwidth(f.y), .04);
  float inside = smoothstep(.5 - soft * .5, .5 + soft, f.y);
  if (inside <= 0.) { color = vec4(back, 1.); return; }

  // ---- The surface.
  // The body is a crowd of overlapping bumps: looking at it a little blurred makes it one skin.
  float body = clamp(f.w / max(f.y, .001), 0., 1.);
  float lod = body * 2.6;
  vec2 e = texel * mix(1.25, 7., body);
  vec2 g = vec2(surface(uv + vec2(e.x, 0.), lod) - surface(uv - vec2(e.x, 0.), lod), surface(uv + vec2(0., e.y), lod) - surface(uv - vec2(0., e.y), lod));
  vec3 n = normalize(vec3(-g * mix(.62, .46, body) * stage.z / (2. * e * size), 1.));
  float tone = f.z / max(f.y, .001);
  vec2 lit = light(n, tone);
  lit.x += min(tone, .2) * 2.6 * (1. - body);
  // Light creeps around a body's outline, white from above and red from below.
  float brim = body * smoothstep(3.2, .5, f.y);
  lit += brim * vec2(.75, .85 * smoothstep(.0, .55, n.y));

  // ---- The cells. They swell towards the light until they touch and turn to gloss.
  vec2 c = crowd((p + n.xy * vec2(9., -9.)) / 4.4 + vec2(time * .12, 0.));
  float v = lit.x + (c.y - .5) * .22;
  float wide = mix(.20, .86, smoothstep(.02, .95, v)), aa = .5 / (4.4 * zoom) + .05;
  float dot_ = smoothstep(wide + aa, wide - aa, c.x);
  vec3 red = mix(vec3(.50, .035, .09), vec3(1., .13, .21), smoothstep(.15, .95, v));
  red = mix(red, vec3(1., .42, .42), smoothstep(.95, 1.5, v));
  vec3 ink = mix(vec3(.075, .016, .026), red, dot_);
  // White breaks up into the same cells where it fades out.
  float white = smoothstep(0., .62, lit.y - .16 - c.x * .75 * (1. - smoothstep(.75, 1.25, lit.y)));
  vec3 pale = mix(vec3(1., .36, .38), BONE, smoothstep(.35, .85, lit.y));
  ink = mix(ink, pale, white);

  vec3 all = mix(back, ink, inside);
  all += (hash(gl_FragCoord.xy + fract(time) * 61.) - .5) * .035;
  color = vec4(all, 1.);
}`

// Enough for a sharp picture on any screen, without filling a 5K one four times over.
const MOST_PIXELS = 3.5e6

/** Returns `paint(cells, count, frame, width, height)`, or a no-op where the GPU can't do this. */
export function scenePainter(canvas) {
  const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, depth: false })
  if (!gl) return () => {}
  let kit, field

  const program = (vertex, fragment) => {
    const p = gl.createProgram()
    for (const [type, source] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) {
      const shader = gl.createShader(type)
      gl.shaderSource(shader, source)
      gl.compileShader(shader)
      gl.attachShader(p, shader)
      gl.deleteShader(shader)
    }
    gl.linkProgram(p)
    if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw Error(gl.getProgramInfoLog(p) || 'The scene shader failed')
    const at = {}
    for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) {
      const { name } = gl.getActiveUniform(p, i)
      at[name] = gl.getUniformLocation(p, name)
    }
    return { p, at }
  }

  const setup = () => {
    field = null
    // The drops add up to more than 1, so this needs a target that holds large numbers.
    if (!gl.getExtension('EXT_color_buffer_float') && !gl.getExtension('EXT_color_buffer_half_float')) return
    const splat = program(SPLAT_VERTEX, SPLAT_FRAGMENT), print = program(QUAD, PRINT)
    const vao = gl.createVertexArray(), buffer = gl.createBuffer()
    gl.bindVertexArray(vao)
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer)
    for (let i = 0; i < 2; i++) {
      gl.enableVertexAttribArray(i)
      gl.vertexAttribPointer(i, 4, gl.FLOAT, false, CELL, i * 16)
      gl.vertexAttribDivisor(i, 1)
    }
    kit = { splat, print, vao, buffer, room: 0, empty: gl.createVertexArray() }
  }

  const resize = (w, h) => {
    if (field?.w === w && field.h === h) return
    if (field) { gl.deleteTexture(field.t); gl.deleteFramebuffer(field.frame) }
    const t = gl.createTexture(), frame = gl.createFramebuffer()
    gl.bindTexture(gl.TEXTURE_2D, t)
    gl.texStorage2D(gl.TEXTURE_2D, Math.floor(Math.log2(Math.max(w, h))) + 1, gl.RGBA16F, w, h)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR)
    for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE)
    gl.bindFramebuffer(gl.FRAMEBUFFER, frame)
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0)
    field = { t, frame, w, h }
  }

  setup()
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); kit = null })
  canvas.addEventListener('webglcontextrestored', setup)

  return (cells, count, [cx, cy, scale, time], width, height) => {
    if (!kit || !width || !height) return
    const zoom = Math.min(devicePixelRatio || 1, 3, Math.sqrt(MOST_PIXELS / (width * height)))
    const w = Math.max(1, Math.round(width * zoom)), h = Math.max(1, Math.round(height * zoom))
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h }
    // The field is smooth, so half the pixels are plenty.
    resize(Math.max(1, Math.ceil(w / 2)), Math.max(1, Math.ceil(h / 2)))
    const { splat, print } = kit

    gl.bindFramebuffer(gl.FRAMEBUFFER, field.frame)
    gl.viewport(0, 0, field.w, field.h)
    gl.clearColor(0, 0, 0, 0)
    gl.clear(gl.COLOR_BUFFER_BIT)
    gl.bindVertexArray(kit.vao)
    gl.bindBuffer(gl.ARRAY_BUFFER, kit.buffer)
    if (cells.byteLength > kit.room) gl.bufferData(gl.ARRAY_BUFFER, kit.room = cells.byteLength, gl.DYNAMIC_DRAW)
    gl.bufferSubData(gl.ARRAY_BUFFER, 0, cells)
    gl.useProgram(splat.p)
    gl.uniform2f(splat.at.size, width, height)
    gl.uniform3f(splat.at.stage, cx, cy, scale)
    gl.uniform1f(splat.at.texel, width / field.w)
    gl.enable(gl.BLEND)
    gl.blendFunc(gl.ONE, gl.ONE)
    gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, count)
    gl.disable(gl.BLEND)

    gl.bindFramebuffer(gl.FRAMEBUFFER, null)
    gl.viewport(0, 0, w, h)
    gl.bindVertexArray(kit.empty)
    gl.activeTexture(gl.TEXTURE0)
    gl.bindTexture(gl.TEXTURE_2D, field.t)
    gl.generateMipmap(gl.TEXTURE_2D)
    gl.useProgram(print.p)
    gl.uniform1i(print.at.field, 0)
    gl.uniform2f(print.at.size, width, height)
    gl.uniform2f(print.at.texel, 1 / field.w, 1 / field.h)
    gl.uniform3f(print.at.stage, cx, cy, scale)
    gl.uniform1f(print.at.time, time)
    gl.uniform1f(print.at.zoom, zoom)
    gl.drawArrays(gl.TRIANGLES, 0, 3)
  }
}
