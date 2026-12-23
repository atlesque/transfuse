// Fills the triangles Blood computed. All 3D work (motion, light, depth, projection) happens in
// studio/scene.blood; this only turns 64-byte TriInst records into pixels.
import { STRIDE } from './vendor/abi.js'

const VERTEX = `#version 300 es
layout(location=0) in vec2 a; layout(location=1) in vec2 b; layout(location=2) in vec2 c;
layout(location=3) in vec4 inkA; layout(location=4) in vec4 inkB; layout(location=5) in vec4 inkC;
uniform vec2 size; out vec3 ink;
void main() {
  vec2 p = gl_VertexID == 0 ? a : gl_VertexID == 1 ? b : c;
  ink = gl_VertexID == 0 ? inkA.rgb : gl_VertexID == 1 ? inkB.rgb : inkC.rgb;
  gl_Position = vec4(p.x / size.x * 2. - 1., 1. - p.y / size.y * 2., 0., 1.);
}`

// Inks arrive linear. A pinch of noise keeps the dark glow from banding.
const FRAGMENT = `#version 300 es
precision highp float; in vec3 ink; out vec4 color;
void main() {
  vec3 c = clamp(ink, 0., 1.);
  vec3 s = mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c));
  float n = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) - .5;
  color = vec4(s + n / 255., 1.);
}`

export function scenePainter(canvas) {
  const gl = canvas.getContext('webgl2', { antialias: true, alpha: false, powerPreference: 'low-power' })
  if (!gl) return () => {}
  let program, size, buffer, room
  const setup = () => {
    room = 0
    program = gl.createProgram()
    for (const [type, source] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
      const shader = gl.createShader(type)
      gl.shaderSource(shader, source)
      gl.compileShader(shader)
      gl.attachShader(program, shader)
    }
    gl.linkProgram(program)
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program) || 'The scene shader failed')
    size = gl.getUniformLocation(program, 'size')
    buffer = gl.createBuffer()
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer)
    for (let i = 0; i < 6; i++) {
      gl.enableVertexAttribArray(i)
      if (i < 3) gl.vertexAttribPointer(i, 2, gl.FLOAT, false, STRIDE.tri, i * 8)
      else gl.vertexAttribPointer(i, 4, gl.HALF_FLOAT, false, STRIDE.tri, i * 8)
      gl.vertexAttribDivisor(i, 1)
    }
    gl.useProgram(program)
  }
  setup()
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); program = null })
  canvas.addEventListener('webglcontextrestored', setup)
  return (frame, width, height) => {
    if (!program || !frame.triCount) return
    gl.viewport(0, 0, canvas.width, canvas.height)
    gl.uniform2f(size, width, height)
    if (frame.tris.byteLength > room) {
      room = frame.tris.byteLength * 2
      gl.bufferData(gl.ARRAY_BUFFER, room, gl.DYNAMIC_DRAW)
    }
    gl.bufferSubData(gl.ARRAY_BUFFER, 0, frame.tris)
    gl.drawArraysInstanced(gl.TRIANGLES, 0, 3, frame.triCount)
  }
}
