// CI fixture. The pinned toolkit provides the renderer, input listeners and files.
import { host } from '/js/host.js'
import { files } from '/js/files.js'

const lane = location.search.slice(1)
const attached = lane === 'attached' || lane === 'replay'
if (!attached && lane !== 'bare') throw Error('Invalid lane')
const canvas = document.querySelector('canvas')
let port, refresh = false, dead = false, first, freed = 0
function wake(reason) {
  if (dead) return
  if (reason === 'fonts') refresh = true
  port?.wake()
}
const disk = files('/assets', () => wake('fonts'))
const view = host(canvas, { wake, disk })
const gl = canvas.getContext('webgl2')
if (!gl) throw Error('WebGL2 required')
const [module, tables, bridge] = await Promise.all([
  WebAssembly.compileStreaming(fetch('/counter.wasm')),
  disk.look('lumen', false),
  attached ? import('./attach.mjs') : null
])
const { exports: api } = await WebAssembly.instantiate(module, view.imports(module))
view.memory = api.memory
api.__wasm_call_ctors?.()

// Borrow each argument only for page_open. An allocation may grow memory.
function open() {
  const blocks = []
  try {
    for (const arg of ['/assets', 'lumen', 'blood', tables]) {
      const bytes = typeof arg === 'string' ? new TextEncoder().encode(arg) : arg
      const address = api.blood_alloc(bytes.length, 16) >>> 0
      if (!address) throw Error('Wasm argument allocation failed')
      blocks.push([address, bytes.length])
      new Uint8Array(api.memory.buffer, address, bytes.length).set(bytes)
    }
    return api.page_open(...view.size, 0, 1, 1, ...blocks.flat())
  } finally {
    for (const [address, size] of blocks) api.blood_free(address, size)
  }
}
const handle = open()
if (!handle) throw Error('Missing page handle')
const count = () => Number(api.page_count(handle))
function turn() {
  if (refresh) {
    refresh = false
    if (!api.page_refont(handle)) throw Error('Expired font callback')
  }
  view.tick()
  const due = api.page_turn(handle)
  view.mirror()
  if (first === undefined && view.stats.frames > 0) {
    gl.finish()
    first = performance.now()
  }
  return view.moving() || view.queued ? 0 : due
}
function release() {
  dead = true
  freed++
  gl.getExtension('WEBGL_lose_context')?.loseContext()
}
function close() {
  if (!api.page_close(handle)) throw Error('Page drop failed')
}

// The bare lane directly schedules the same toolkit turn.
function raw() {
  let frame = 0, timer = 0
  function schedule() {
    if (dead || frame) return
    frame = requestAnimationFrame(() => {
      frame = 0
      clearTimeout(timer)
      const delay = turn()
      if (delay === 0) schedule()
      else if (delay > 0) timer = setTimeout(schedule, delay)
    })
  }
  schedule()
  return { wake: schedule, close() {
    cancelAnimationFrame(frame)
    clearTimeout(timer)
    close()
    release()
  } }
}

view.listen(canvas.parentElement)
port = attached
  ? bridge.attach(window, { page_turn: turn, page_count: count, page_close: close }, handle, release)
  : raw()
const late = port.completion?.()
const marks = []
document.addEventListener('visibilitychange', () => marks.push(document.hidden ? 'hide' : 'show'))
window.addEventListener('pagehide', event => {
  if (!event.persisted) {
    if (!dead) port.close()
    sessionStorage.setItem('freed', String(freed))
  }
})
const next = () => new Promise(resolve => requestAnimationFrame(resolve))
while (!first || !document.fonts.size || refresh) await next()
await document.fonts.ready
await next()
if (!view.stats.runs || gl.getError() !== gl.NO_ERROR) throw Error('Missing counter rendering')
window.probe = {
  stale: late,
  read: () => ({ count: count(), frames: view.stats.frames, fonts: document.fonts.size, marks,
                 freed: sessionStorage.getItem('freed') }),
  retire() {
    port.close()
    port.close()
    return freed === 1 && !late() && !api.page_close(handle) && !api.page_refont(handle)
  }
}

if (lane !== 'replay') {
  const stamps = []
  for (let i = 0; i <= 12; i++) {
    stamps.push(await next())
    if (count() !== i) throw Error('Wrong count ' + count() + ' expected ' + i)
    if (i === 12) break
    // RaktUI host pointer down/up use sixteenths of a logical pixel.
    view.push(4, 0, 240 * 16, 160 * 16)
    view.push(5, 0, 240 * 16, 160 * 16)
    // Register the next sample after the queued host turn.
  }
  window.receipt = { lane, stamps, paint: first, text: 'Count ' + count(), frames: view.stats.frames }
  port.close()
}
