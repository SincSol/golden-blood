import { connect } from '../../contract/browser/turn.mjs'

// Isolate the owner and generation checks from browser scheduling and Wasm work.
export function dispatchClock() {
  let pending = null
  let delivered = 0
  const page = {
    document: new EventTarget(),
    addEventListener() {}, removeEventListener() {},
    requestAnimationFrame(cb) {
      if (pending) throw Error('Duplicate wake')
      pending = cb
      return 1
    },
    cancelAnimationFrame() { pending = null }
  }
  function drain() {
    const turn = pending
    pending = null
    turn(0)
  }
  const connection = connect(page, {
    resume() {}, close() {}, turn() { delivered++ }
  })
  drain()
  const samples = []
  for (let i = 0; i < 22; i++) {
    const start = performance.now()
    for (let j = 0; j < 10000; j++) {
      if (!connection.completion()()) throw Error('Lost completion')
      drain()
    }
    samples.push(performance.now() - start)
  }
  connection.close()
  if (delivered !== 220001 || pending) throw Error('Incomplete delivery')
  return samples.slice(2)
}
