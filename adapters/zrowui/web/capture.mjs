// CI-only frame sink for the licensed Wasm demo. No shader or widget implementation.
import { attach } from './attach.mjs'

const canvas = document.querySelector('canvas')
const gl = canvas.getContext('webgl2')
if (!gl) throw Error('WebGL2 unavailable')
const module = await WebAssembly.compileStreaming(fetch('/demo.wasm'))
const buffers = new Map()
const marks = []
let instance, released = 0, frames = 0, ticks = 0, uploads = 0

function upload(key, start, count, stride) {
  const size = Number(count) * stride
  if (!Number.isSafeInteger(size) || size < 0 || size > 32 * 1024 * 1024) throw Error('Invalid upload')
  if (!size) return
  const data = new Uint8Array(instance.exports.memory.buffer, Number(start), size)
  if (!buffers.has(key)) buffers.set(key, gl.createBuffer())
  gl.bindBuffer(gl.ARRAY_BUFFER, buffers.get(key))
  gl.bufferData(gl.ARRAY_BUFFER, data, gl.STREAM_DRAW)
  if (gl.getError() !== gl.NO_ERROR) throw Error('Frame upload failed')
  uploads++
}

function submit(instances, count, batch, length) {
  upload('instances', instances, count, 64)
  upload('batch', batch, length, 36)
  if (Number(count) && Number(length)) frames++
}

const sink = {
  // Test double. The sink supplies placeholder metrics and no glyphs.
  text_measure(_font, size, _weight, _bytes, length, out) {
    const metrics = new Float32Array(instance.exports.memory.buffer, Number(out), 3)
    metrics.set([Number(length) * size / 2, size * 0.75, size * 0.25])
  },
  text_raster_glyph() { return 0 },
  host_clock_ms: () => performance.now(),
  host_log() {}, host_set_cursor() {}, host_play_cue() {},
  gl_upload_atlas(id, x, y, width, height, depth, at, bytes) {
    if (width * height * depth !== Number(bytes)) throw Error('Wrong atlas shape')
    upload('atlas', at, bytes, 1)
  },
  gl_upload_image(id, width, height, at, bytes) { upload('image', at, bytes, 1) },
  gl_render_frame: submit,
  gl_render_effects(instances, count, batch, length, effects, words) {
    upload('effects', effects, words, 4)
    submit(instances, count, batch, length)
  },
  gl_compile_shader() { throw Error('Custom shaders outside this host probe') },
  gl_forget_shader() {}
}
const imports = Object.create(null)
const required = WebAssembly.Module.imports(module)
for (const { name, module: source, kind } of required) {
  if (kind !== 'function' || !Object.hasOwn(sink, name)) throw Error('Unsupported import ' + source + '.' + name + ' in ' + JSON.stringify(required))
  imports[source] ??= Object.create(null)
  imports[source][name] = sink[name]
}

function release() {
  released++
  for (const buffer of buffers.values()) {
    gl.deleteBuffer(buffer)
    if (gl.isBuffer(buffer)) throw Error('Retained WebGL buffer')
  }
  buffers.clear()
  instance = null
  gl.getExtension('WEBGL_lose_context')?.loseContext()
}

instance = await WebAssembly.instantiate(module, imports)
instance.exports.__wasm_call_ctors?.()
const surface = {
  document,
  addEventListener: window.addEventListener.bind(window),
  removeEventListener: window.removeEventListener.bind(window),
  requestAnimationFrame: fn => requestAnimationFrame(t => { ticks++; fn(t) }),
  cancelAnimationFrame: window.cancelAnimationFrame.bind(window)
}
const port = attach(surface, instance, { width: 480, height: 320, dark: false, dpr: 1 }, release)
const previous = port.completion()
document.addEventListener('visibilitychange', () => {
  if (document.hidden && (port.pointer(1, 20, 30, 0, 0) || port.wake())) throw Error('Active while hidden')
  marks.push(document.hidden ? 'hide' : 'show')
})
window.probe = {
  read: () => ({ ticks, frames, uploads, marks, buffers: buffers.size }),
  resize: () => !previous() && port.resize(500, 330, 1),
  retire() {
    const outstanding = port.completion()
    port.wake()
    port.close()
    port.close()
    return released === 1 && !instance && !buffers.size && !outstanding() && !port.resize(480, 320, 1)
  }
}
