import { connect } from '../../contract/browser/turn.mjs'

// Pass openWindow from the pinned ui.web window.js. The caller supplies its renderer.
export async function attach(page, openWindow, bytes, width, height, present) {
  const surface = await openWindow(bytes, width, height, true)
  const turn = time => present(surface.step(time))
  let active = false
  let connection
  try {
    connection = connect(page, {
      resume() { active = true },
      pause() { active = false },
      turn,
      close() { active = false; surface.close() }
    })
  } catch (error) {
    if (!surface.dead) surface.close()
    throw error
  }
  return {
    ...connection,
    input(time, kind, mods, a, b) {
      if (!active || surface.dead) return false
      present(surface.step(time, kind, mods, a, b))
      return true
    }
  }
}
