import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { attach } from './attach.mjs'
import { fixture } from '../../contract/browser/page.mjs'

if (process.argv[2]) {
  const module = await WebAssembly.compile(await readFile(process.argv[2]))
  const exports = WebAssembly.Module.exports(module)
  for (const name of ['page_open', 'page_turn', 'page_count', 'page_close', 'page_refont']) {
    assert(exports.some(e => e.name === name && e.kind === 'function'), name)
  }
}
const page = fixture()
let next
page.setTimeout = (fn, delay) => { assert.equal(delay, 30); next = fn; return 0 }
page.clearTimeout = id => { assert.equal(id, 0); next = null }
let turns = 0
let closed = 0
let released = 0
const host = {
  page_turn(handle) {
    assert.equal(handle, 7n)
    turns++
    return [30, 0, -1][turns - 1]
  },
  page_count() { return 0n },
  page_close(handle) { assert.equal(handle, 7n); closed++ }
}
const port = attach(page, host, 7n, () => released++)
page.flush(1)
const old = next
page.visibility(true)
assert.equal(next, null)
page.visibility(false)
page.flush(2)
page.flush(3)
assert.equal(old(), false)
assert.equal(page.frames.size, 0)
page.emit('pagehide')
port.close()
page.verify(false)
assert.deepEqual([turns, closed, released], [3, 1, 1])
console.log('RaktUI page deadlines, hidden timer cancellation and teardown passed')
