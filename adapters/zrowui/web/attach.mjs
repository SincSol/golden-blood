import { connect } from '../../contract/browser/turn.mjs'

// A fresh instance and host resources belong to this page until release().
export function attach(page, instance, size, release) {
  let api = instance.exports
  let active = false
  let port
  let retired = false
  function close() {
    if (retired) return
    retired = true
    active = false
    // A queued completion can keep the port reachable after teardown.
    api = null
    const dispose = release
    release = null
    dispose()
  }
  try {
    for (const op of ['init', 'resize', 'tick', 'pointer']) {
      if (typeof api?.['zrowui_wasm_' + op] !== 'function') throw new Error('GB621 Missing ' + op)
    }
    port = connect(page, {
      resume() { active = true },
      pause() { active = false },
      turn(time) {
        const flags = api.zrowui_wasm_tick(time)
        if (flags & 2) port.wake()
      },
      close
    })
    const code = api.zrowui_wasm_init(size.width, size.height, size.dpr, Number(size.dark))
    if (code !== 0) throw new Error('GB622 zrowui init failed ' + code)
  } catch (error) {
    if (port) port.close()
    else close()
    throw error
  }
  return {
    ...port,
    resize(width, height, dpr) {
      if (!active) return false
      api.zrowui_wasm_resize(width, height, dpr)
      port.wake()
      return true
    },
    pointer(kind, x, y, button, mods) {
      if (!active) return false
      api.zrowui_wasm_pointer(kind, x, y, button, mods)
      port.wake()
      return true
    }
  }
}
