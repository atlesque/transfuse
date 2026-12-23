// Lights the cells Blood has placed. All motion happens in studio/scene.blood; this turns its
// 48-byte cells into pixels: lamps and reflections per pixel, a soft bloom, then a clean finish.
export const CELL = 48

const QUAD = `#version 300 es
out vec2 uv;
void main() { uv = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(uv * 2. - 1., 0., 1.); }`

// A red blood cell is the same all the way round, so its axis is all the turning it needs.
const CELL_VERTEX = `#version 300 es
layout(location=0) in vec2 at;    // angle from the pole, angle around the axis
layout(location=1) in vec4 place; // centre, radius
layout(location=2) in vec4 axis;  // axis, softness
layout(location=3) in vec4 ink;   // colour, light
uniform vec2 size; uniform vec3 stage;
out vec3 normal; out vec3 spot; flat out vec4 tint; flat out float soft; out float thin;
const float EYE = 4.2;
void main() {
  float s = sin(at.x), c = cos(at.x), s2 = s * s;
  float q = .15 + 1.2 * s2 - .67 * s2 * s2;
  float slope = c * c * (2.4 * s - 2.68 * s2 * s) - s * q;
  vec3 n = axis.xyz, flatwise = vec3(n.z, 0., -n.x);
  float len = length(flatwise);
  vec3 u = len > .001 ? flatwise / len : vec3(1., 0., 0.);
  vec3 across = u * cos(at.y) + cross(n, u) * sin(at.y);
  vec2 turn = normalize(vec2(-slope, c));
  normal = across * turn.x + n * turn.y;
  spot = place.xyz + (across * s + n * (c * q)) * place.w;
  thin = 1. - smoothstep(.1, .8, s);
  tint = ink; soft = axis.w;
  float depth = EYE / (EYE - spot.z) * stage.z;
  vec2 p = vec2(stage.x + spot.x * depth, stage.y - spot.y * depth);
  gl_Position = vec4(p.x / size.x * 2. - 1., 1. - p.y / size.y * 2., -(spot.z + 3.) / 7., 1.);
}`

// Keep the lamps in step with `shade` in studio/mesh.blood.
const CELL_FRAGMENT = `#version 300 es
precision highp float;
in vec3 normal; in vec3 spot; flat in vec4 tint; flat in float soft; in float thin; out vec4 color;
float lamp(vec3 r, vec3 centre, vec3 spread) { vec3 d = (r - centre) / spread; return exp(-dot(d, d)); }
vec3 lit(vec3 n, vec3 v, vec3 ink, float light) {
  float front = clamp(dot(n, v), 0., 1.);
  float key = max(0., dot(n, vec3(-.45, .72, .53)) * .6 + .4);
  float rim = pow(1. - front, 3.);
  float tuck = mix(.32, 1., smoothstep(0., .65, front));
  vec3 r = 2. * dot(n, v) * n - v;
  // A long window up left, its glow, a strip on the right and a cool-to-warm bounce from below.
  float gloss = 1.5 * lamp(r, vec3(-.50, .74, .45), vec3(.34, .115, .6))
              + .12 * lamp(r, vec3(-.50, .72, .50), vec3(.70, .36, .9))
              + .55 * lamp(r, vec3(-.90, -.10, .05), vec3(.10, .42, .5))
              + .42 * lamp(r, vec3(.72, -.50, -.30), vec3(.30, .13, .6));
  // Light that enters a cell comes out redder, most of all where the cell is thin.
  float pale = min(ink.r, min(ink.g, ink.b)) / max(max(ink.r, max(ink.g, ink.b)), .001);
  vec3 deep = mix(ink * ink * vec3(1.15, .5, .6), ink * vec3(.66, .55, .54), pale);
  float through = max(0., dot(n, vec3(.5, -.62, .4)));
  vec3 body = mix(deep, ink, clamp(key * 1.25, 0., 1.)) * (.05 + 1.0 * key * key) * tuck;
  body += deep * (through * .34 + thin * .10);
  body += ink * rim * .35 + vec3(.06, .006, .010) * rim;
  return light * (body + vec3(1., .93, .88) * gloss * mix(.4, 1., tuck) * (.72 + .7 * rim));
}
void main() {
  vec3 n = normalize(normal), v = normalize(vec3(0., 0., 4.2) - spot);
  if (soft > 0.) {
    // Out of focus nothing is crisp: an even glow that melts away at the outline.
    float face = clamp(dot(n, v), 0., 1.);
    color = vec4(tint.rgb * (.55 + .45 * n.y), 1.) * (tint.a * smoothstep(0., soft, face * face));
    return;
  }
  // Bright enough to bloom, but tame enough that edges stay smooth.
  color = vec4(min(lit(n, v, tint.rgb, tint.a), vec3(1.6)), 1.);
}`

// The same cells once more, small: only which way each one faces.
const FACING_FRAGMENT = `#version 300 es
precision highp float; in vec3 normal; out vec4 color;
void main() { color = vec4(normalize(normal) * .5 + .5, 1.); }`

const BACKDROP = `#version 300 es
precision highp float; in vec2 uv; out vec4 color;
uniform vec2 size; uniform vec3 stage; uniform float time;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.99, 78.23))) * 43758.55); }
void main() {
  vec2 p = vec2(uv.x, 1. - uv.y) * size, d = (p - stage.xy) / stage.z;
  float pool = exp(-dot(d, d * vec2(.55, .85)));
  // Two slow veils keep the dark from looking flat.
  float veil = sin(d.x * 1.3 + time * .07 + sin(d.y * 1.7 - time * .05) * 1.2) * sin(d.y * 1.1 - d.x * .5 + time * .04);
  vec3 c = vec3(.0060, .0018, .0030) + vec3(.052, .0030, .0076) * pool * (1. + .28 * veil);
  // Alpha marks where cells are, so the backdrop has none.
  color = vec4(c, 0.);
}`

const BLUR = `#version 300 es
precision highp float; in vec2 uv; out vec4 color;
uniform sampler2D from; uniform vec2 way; uniform float cut;
vec4 take(vec2 o) { vec4 c = texture(from, uv + o); return cut > 0. ? c * smoothstep(cut, cut + .6, max(c.r, max(c.g, c.b))) : c; }
void main() {
  color = take(vec2(0.)) * .2270 + (take(way * 1.3846) + take(-way * 1.3846)) * .3162
        + (take(way * 3.2308) + take(-way * 3.2308)) * .0703;
}`

const FINISH = `#version 300 es
precision highp float; in vec2 uv; out vec4 color;
uniform sampler2D sharp, near, wide, coat;
float lamp(vec3 r, vec3 centre, vec3 spread) { vec3 d = (r - centre) / spread; return exp(-dot(d, d)); }
void main() {
  vec4 plain = texture(sharp, uv);
  vec3 c = plain.rgb;
  // The blurred directions of neighbouring cells form one liquid skin over the crowd: it shades the
  // shape as a whole and carries the long reflections.
  vec4 skin = texture(coat, uv);
  float wet = plain.a * smoothstep(.2, .8, skin.a);
  if (wet > 0.) {
    vec3 n = skin.xyz / skin.a * 2. - 1.;
    // Blurring shortens a direction where cells disagree, which is where the surface curves.
    n = normalize(vec3(n.xy * 1.5, max(n.z, .05)));
    vec3 r = 2. * n.z * n - vec3(0., 0., 1.);
    float key = max(0., dot(n, vec3(-.50, .66, .56)) * .65 + .35);
    float edge = pow(1. - n.z, 2.);
    c *= mix(1., .16 + 1.02 * key * key + .12 * n.z, wet);
    float gloss = .62 * lamp(r, vec3(-.52, .70, .45), vec3(.26, .10, .6))
                + .07 * lamp(r, vec3(-.50, .70, .50), vec3(.75, .45, .9))
                + .26 * lamp(r, vec3(-.93, -.15, -.05), vec3(.12, .45, .5))
                + .14 * lamp(r, vec3(.74, -.52, -.30), vec3(.28, .14, .6));
    c += wet * (vec3(1., .86, .80) * gloss * .6 + vec3(.42, .02, .04) * edge * .35);
  }
  c += texture(near, uv).rgb * .20 + texture(wide, uv).rgb * vec3(.34, .20, .20);
  // Only the brightest tones bend, so a picture's own colours come through.
  c = mix(c, .8 + .2 * (1. - exp(-(c - .8) / .2)), step(.8, c));
  c *= 1. - .45 * smoothstep(.25, .75, length(uv - .5));
  vec3 s = mix(c * 12.92, 1.055 * pow(max(c, 0.), vec3(1. / 2.4)) - .055, step(.0031308, c));
  // A pinch of noise keeps the dark from banding.
  float n = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) - .5;
  color = vec4(s + n / 255., 1.);
}`

const RINGS = 22, SEGMENTS = 36
// Enough for a sharp picture on any screen, without filling a 5K one four times over.
const MOST_PIXELS = 3.5e6

/** Returns `paint(cells, count, frame, width, height)`, or a no-op without WebGL2. */
export function scenePainter(canvas) {
  const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, depth: false })
  if (!gl) return () => {}
  let kit, targets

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
    targets = null
    // Without half-float targets the scene still works; only the bloom gets weaker.
    const deep = !!(gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float'))
    const format = deep ? gl.RGBA16F : gl.RGBA8
    const samples = Math.min(4, ...gl.getInternalformatParameter(gl.RENDERBUFFER, format, gl.SAMPLES).slice(0, 1))
    const cells = program(CELL_VERTEX, CELL_FRAGMENT), facing = program(CELL_VERTEX, FACING_FRAGMENT)
    const mesh = [], index = []
    for (let r = 0; r <= RINGS; r++) for (let s = 0; s <= SEGMENTS; s++) mesh.push(r / RINGS * Math.PI, s / SEGMENTS * 2 * Math.PI)
    const row = SEGMENTS + 1
    for (let r = 0; r < RINGS; r++) for (let s = 0; s < SEGMENTS; s++) {
      const a = r * row + s
      index.push(a, a + row, a + 1, a + 1, a + row, a + row + 1)
    }
    const vao = gl.createVertexArray()
    gl.bindVertexArray(vao)
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(mesh), gl.STATIC_DRAW)
    gl.enableVertexAttribArray(0)
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(index), gl.STATIC_DRAW)
    const buffer = gl.createBuffer()
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer)
    for (let i = 1; i < 4; i++) { gl.enableVertexAttribArray(i); gl.vertexAttribDivisor(i, 1) }
    kit = {
      format, samples, cells, facing, vao, buffer, room: 0, indices: index.length, empty: gl.createVertexArray(),
      backdrop: program(QUAD, BACKDROP), blur: program(QUAD, BLUR), finish: program(QUAD, FINISH),
    }
  }

  const texture = (w, h) => {
    const t = gl.createTexture()
    gl.bindTexture(gl.TEXTURE_2D, t)
    gl.texStorage2D(gl.TEXTURE_2D, 1, kit.format, w, h)
    for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.LINEAR)
    for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE)
    const frame = gl.createFramebuffer()
    gl.bindFramebuffer(gl.FRAMEBUFFER, frame)
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0)
    return { t, frame, w, h, free() { gl.deleteTexture(t); gl.deleteFramebuffer(frame) } }
  }

  const resize = (w, h) => {
    if (targets?.w === w && targets.h === h) return
    targets?.free()
    const frame = gl.createFramebuffer()
    gl.bindFramebuffer(gl.FRAMEBUFFER, frame)
    const keep = [[kit.format, gl.COLOR_ATTACHMENT0], [gl.DEPTH_COMPONENT24, gl.DEPTH_ATTACHMENT]].map(([format, spot]) => {
      const b = gl.createRenderbuffer()
      gl.bindRenderbuffer(gl.RENDERBUFFER, b)
      gl.renderbufferStorageMultisample(gl.RENDERBUFFER, kit.samples, format, w, h)
      gl.framebufferRenderbuffer(gl.FRAMEBUFFER, spot, gl.RENDERBUFFER, b)
      return b
    })
    const at = n => [Math.max(1, Math.ceil(w / n)), Math.max(1, Math.ceil(h / n))]
    const coat = [texture(...at(4)), texture(...at(4))]
    const depth = gl.createRenderbuffer()
    gl.bindRenderbuffer(gl.RENDERBUFFER, depth)
    gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT16, coat[0].w, coat[0].h)
    gl.bindFramebuffer(gl.FRAMEBUFFER, coat[0].frame)
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, depth)
    keep.push(depth)
    const views = [texture(w, h), texture(...at(4)), texture(...at(4)), texture(...at(8)), texture(...at(8))]
    targets = {
      w, h, frame, views, coat,
      free() { gl.deleteFramebuffer(frame); keep.forEach(b => gl.deleteRenderbuffer(b)); [...views, ...coat].forEach(v => v.free()) },
    }
  }

  const pass = (tool, to, from, set) => {
    gl.bindFramebuffer(gl.FRAMEBUFFER, to?.frame ?? null)
    gl.viewport(0, 0, to?.w ?? canvas.width, to?.h ?? canvas.height)
    gl.useProgram(tool.p)
    from.forEach((v, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, v.t) })
    set(tool.at)
    gl.drawArrays(gl.TRIANGLES, 0, 3)
  }

  setup()
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); kit = null })
  canvas.addEventListener('webglcontextrestored', setup)

  return (cells, count, [cx, cy, scale, time, blurred], width, height) => {
    if (!kit || !width || !height) return
    const zoom = Math.min(devicePixelRatio || 1, 3, Math.sqrt(MOST_PIXELS / (width * height)))
    const w = Math.max(1, Math.round(width * zoom)), h = Math.max(1, Math.round(height * zoom))
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h }
    resize(w, h)
    const { cells: tool, facing, backdrop, blur, finish } = kit
    const [coat, coatB] = targets.coat
    const [sharp, near, nearB, wide, wideB] = targets.views

    const load = () => {
      gl.bindBuffer(gl.ARRAY_BUFFER, kit.buffer)
      if (cells.byteLength > kit.room) gl.bufferData(gl.ARRAY_BUFFER, kit.room = cells.byteLength, gl.DYNAMIC_DRAW)
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, cells)
      for (const t of [facing, tool]) {
        gl.useProgram(t.p)
        gl.uniform2f(t.at.size, width, height)
        gl.uniform3f(t.at.stage, cx, cy, scale)
      }
    }
    const draw = (first, n) => {
      for (let i = 0; i < 3; i++) gl.vertexAttribPointer(i + 1, 4, gl.FLOAT, false, CELL, first * CELL + i * 16)
      if (n > 0) gl.drawElementsInstanced(gl.TRIANGLES, kit.indices, gl.UNSIGNED_SHORT, 0, n)
    }

    gl.disable(gl.BLEND)
    gl.disable(gl.DEPTH_TEST)
    const soften = (to, from, x, y, cut) => pass(blur, to, [from], at => { gl.uniform2f(at.way, x, y); gl.uniform1f(at.cut, cut) })
    // The cells far behind are drawn small and blurred, like a lens would.
    gl.bindVertexArray(kit.vao)
    load()
    gl.bindFramebuffer(gl.FRAMEBUFFER, coat.frame)
    gl.viewport(0, 0, coat.w, coat.h)
    gl.clearColor(0, 0, 0, 0)
    gl.clear(gl.COLOR_BUFFER_BIT)
    gl.enable(gl.CULL_FACE)
    gl.enable(gl.BLEND)
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
    gl.useProgram(tool.p)
    draw(0, blurred)
    gl.disable(gl.BLEND)
    gl.disable(gl.CULL_FACE)
    gl.bindVertexArray(kit.empty)
    for (const reach of [.012, .02]) {
      const far = reach * scale * coat.w / width
      soften(coatB, coat, far / coat.w, 0, 0)
      soften(coat, coatB, 0, far / coat.h, 0)
    }
    pass(backdrop, targets, [], at => {
      gl.uniform2f(at.size, width, height)
      gl.uniform3f(at.stage, cx, cy, scale)
      gl.uniform1f(at.time, time)
    })

    gl.enable(gl.BLEND)
    gl.colorMask(true, true, true, false)
    soften(targets, coat, 0, 0, 0)
    gl.colorMask(true, true, true, true)
    gl.disable(gl.BLEND)

    gl.bindVertexArray(kit.vao)
    gl.useProgram(tool.p)
    gl.enable(gl.CULL_FACE)
    gl.enable(gl.DEPTH_TEST)
    gl.depthMask(true)
    gl.clear(gl.DEPTH_BUFFER_BIT)
    draw(blurred, count - blurred)
    gl.bindFramebuffer(gl.FRAMEBUFFER, coat.frame)
    gl.viewport(0, 0, coat.w, coat.h)
    gl.clearColor(0, 0, 0, 0)
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT)
    gl.useProgram(facing.p)
    draw(blurred, count - blurred)
    gl.disable(gl.CULL_FACE)
    gl.disable(gl.DEPTH_TEST)

    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, targets.frame)
    gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, sharp.frame)
    gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.COLOR_BUFFER_BIT, gl.NEAREST)
    gl.invalidateFramebuffer(gl.READ_FRAMEBUFFER, [gl.COLOR_ATTACHMENT0, gl.DEPTH_ATTACHMENT])

    gl.bindVertexArray(kit.empty)
    soften(nearB, sharp, 1 / near.w, 0, .55)
    soften(near, nearB, 0, 1 / near.h, 0)
    let last = near
    for (const step of [1, 2, 4, 6]) {
      soften(wideB, last, step / wide.w, 0, 0)
      soften(wide, wideB, 0, step / wide.h, 0)
      last = wide
    }
    // As wide as a cell and its neighbours, whatever the window's size.
    for (const reach of [.022, .04, .03]) {
      const far = reach * scale * coat.w / width
      soften(coatB, coat, far / coat.w, 0, 0)
      soften(coat, coatB, 0, far / coat.h, 0)
    }
    pass(finish, null, [sharp, near, wide, coat], at => {
      gl.uniform1i(at.sharp, 0); gl.uniform1i(at.near, 1); gl.uniform1i(at.wide, 2); gl.uniform1i(at.coat, 3)
    })
  }
}
