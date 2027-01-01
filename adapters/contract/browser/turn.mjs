// One connection per browsing context. The toolkit owns painting and input.
const connections = new WeakMap()

export function connect(page, host) {
  const doc = page.document
  if (connections.has(page)) throw new Error('GB611 Duplicate browser attachment')
  let closed = false
  let visible = false
  let suspended = false
  let scheduled = null
  let generation = 0

  function wake() {
    if (!visible || closed || scheduled !== null) return false
    const lease = generation
    scheduled = page.requestAnimationFrame(time => {
      if (closed || !visible || generation !== lease) return
      scheduled = null
      host.turn(time)
    })
    return true
  }

  function completion() {
    const lease = generation
    return () => visible && !closed && generation === lease && wake()
  }

  function invalidate() {
    generation++
    if (scheduled !== null) page.cancelAnimationFrame(scheduled)
    scheduled = null
    visible = false
  }

  function visibility() {
    if (closed) return
    const next = !suspended && !doc.hidden
    if (visible === next) return
    if (!next) {
      invalidate()
      host.pause()
    } else {
      visible = true
      host.resume()
      wake()
    }
  }

  function hide(event) {
    if (!event.persisted) return close()
    suspended = true
    visibility()
  }

  function show() {
    suspended = false
    visibility()
  }

  function close() {
    if (closed) return
    closed = true
    invalidate()
    doc.removeEventListener('visibilitychange', visibility)
    page.removeEventListener('pagehide', hide)
    page.removeEventListener('pageshow', show)
    connections.delete(page)
    host.close()
  }

  const connection = { close, wake, completion }
  connections.set(page, connection)
  doc.addEventListener('visibilitychange', visibility)
  page.addEventListener('pagehide', hide)
  page.addEventListener('pageshow', show)
  try {
    visibility()
    return connection
  } catch (error) {
    close()
    throw error
  }
}
