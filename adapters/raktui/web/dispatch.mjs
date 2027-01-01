import { attach } from './attach.mjs'

// Isolate adapter dispatch from time inside the toolkit or renderer.
export function measure() {
  let callback, turns = 0
  const page = {
    document: new EventTarget(),
    addEventListener() {}, removeEventListener() {},
    requestAnimationFrame(fn) {
      if (callback) throw Error('Duplicate frame')
      callback = fn
      return 1
    },
    cancelAnimationFrame() { callback = null }
  }
  const port = attach(page, {
    page_turn() { turns++; return -1 }, page_close() {}, page_count() { return 0n }
  }, 1n, () => {})
  function flush() {
    const fn = callback
    callback = null
    fn(0)
  }
  flush()
  const times = []
  for (let round = 0; round < 22; round++) {
    const start = performance.now()
    for (let i = 0; i < 10000; i++) {
      if (!port.completion()()) throw Error('Missing wake')
      flush()
    }
    times.push(performance.now() - start)
  }
  port.close()
  if (callback || turns !== 220001) throw Error('Unexpected dispatch count')
  return times.slice(2)
}
