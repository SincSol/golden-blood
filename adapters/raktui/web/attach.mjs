import { connect } from '../../contract/browser/turn.mjs'

// Called by the isolated toolkit host after page_open has returned a handle.
export function attach(page, api, handle, release) {
  let timer = null
  let port
  let closed = false
  function dispose() {
    if (closed) return
    closed = true
    clear()
    try {
      if (handle && typeof api?.page_close === 'function') api.page_close(handle)
    } finally { release() }
  }
  function clear() {
    if (timer !== null) page.clearTimeout(timer)
    timer = null
  }
  try {
    if (!handle || ['turn', 'close', 'count'].some(key => typeof api['page_' + key] !== 'function')) {
      throw new Error('GB635 Invalid page or toolkit exports')
    }
    port = connect(page, {
      resume() {},
      pause: clear,
      turn() {
        clear()
        const due = api.page_turn(handle)
        if (due === 0) port.wake()
        else if (due > 0) timer = page.setTimeout(port.completion(), Math.min(due, 1e9))
      },
      close: dispose
    })
    return port
  } catch (error) {
    dispose()
    throw error
  }
}
