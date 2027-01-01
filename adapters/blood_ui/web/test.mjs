import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { pathToFileURL } from 'node:url'
import { attach } from './attach.mjs'
import { fixture } from '../../contract/browser/page.mjs'

const stage = process.argv[2]
const { openWindow } = await import(pathToFileURL(stage + '/pkg/ui/web/js/window.js'))
const bytes = await readFile(stage + '/surface.wasm')
const page = fixture()
for (let reload = 0; reload < 2; reload++) {
  let labels
  const connection = await attach(page, openWindow, bytes, 480, 320, frame => {
    labels = frame.runs.map(run => run.text)
  })
  page.verify(true)
  const staleFrame = [...page.frames.values()][0]
  const late = connection.completion()
  page.visibility(true)
  assert.equal(page.frames.size, 0)
  assert.equal(connection.input(5, 4, 0, 3840, 2560), false)
  page.visibility(false)
  staleFrame(6)
  assert.equal(labels, undefined)
  assert.equal(late(), false)
  page.flush(10)
  assert(labels.includes('Count 0'), JSON.stringify(labels))
  connection.input(20, 4, 0, 240 * 16, 160 * 16)
  connection.input(30, 5, 0, 240 * 16, 160 * 16)
  page.emit('pagehide', { persisted: true })
  page.visibility(false)
  assert.equal(connection.wake(), false)
  page.emit('pageshow')
  page.flush(40)
  assert(labels.includes('Count 1'), JSON.stringify(labels))
  page.verify(true)
  page.emit('pagehide')
  page.verify(false)
  assert.equal(connection.input(50, 4, 0, 0, 0), false)
  connection.close()
}
console.log('Blood ui.web counter, visibility, restore and reload passed')
