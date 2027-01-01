import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { fixture } from '../../contract/browser/page.mjs'
import { attach } from './attach.mjs'

const page = fixture()
const size = { width: 480, height: 320, dpr: 1, dark: false }
const calls = []
const instance = { exports: {
  zrowui_wasm_init(...args) { calls.push(args); return 0 },
  zrowui_wasm_tick(time) { calls.push(time); return time === 1 ? 3 : 1 },
  zrowui_wasm_pointer(...args) { calls.push(args) },
  zrowui_wasm_resize(...args) { calls.push(args) }
} }
if (process.argv[2]) {
  const module = await WebAssembly.compile(await readFile(process.argv[2]))
  const names = new Set(WebAssembly.Module.exports(module).filter(e => e.kind === 'function').map(e => e.name))
  for (const name of Object.keys(instance.exports)) assert(names.has(name), name)
  console.log('Pinned zrowui Wasm exports present')
}
let releases = 0
const release = () => { releases++ }
const first = attach(page, instance, size, release)
const old = first.completion()
page.verify(true)
page.flush(1)
assert.equal(page.frames.size, 1)
page.visibility(true)
assert.equal(page.frames.size, 0)
assert.equal(first.pointer(1, 20, 30, 0, 0), false)
page.visibility(false)
page.flush(2)
assert.equal(old(), false)
assert(first.resize(320, 480, 2))
assert(first.pointer(1, 20, 30, 0, 0))
const stale = [...page.frames.values()][0]
const outstanding = first.completion()
page.emit('pagehide')
first.close()
page.verify(false)
assert.equal(releases, 1)
const second = attach(page, instance, size, release)
stale(3)
assert.equal(outstanding(), false)
page.flush(4)
assert.deepEqual(calls, [[480, 320, 1, 0], 1, 2, [320, 480, 2], [1, 20, 30, 0, 0], [480, 320, 1, 0], 4])
second.close()
assert.throws(() => attach(page, { exports: {} }, size, release), /GB621/)
assert.equal(releases, 3)
page.verify(false)
console.log('zrowui visibility, restore and detached completion trace passed')

const occupied = attach(page, instance, size, release)
const before = calls.length
assert.throws(() => attach(page, instance, size, release), /GB611/)
assert.equal(calls.length, before, 'a duplicate must not reinitialize the live instance')
assert.equal(occupied.wake(), false)
occupied.close()
const broken = { exports: { ...instance.exports, zrowui_wasm_init() { return -1 } } }
assert.throws(() => attach(page, broken, size, release), /GB622/)
page.verify(false)
assert.equal(page.frames.size, 0)
assert.equal(releases, 6)
assert.equal(occupied.pointer(1, 2, 3, 0, 0), false)
assert.equal(occupied.resize(1, 1, 1), false)
