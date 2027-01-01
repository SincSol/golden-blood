import assert from 'node:assert/strict'

// Deterministic host used only in tests. Retain cancelled callbacks to simulate races.
export function fixture() {
  let id = 0
  const frames = new Map()
  function events() {
    const listeners = new Map()
    return {
      addEventListener(name, fn) {
        assert(!listeners.has(name), 'Duplicate listener ' + name)
        listeners.set(name, fn)
      },
      removeEventListener(name, fn) {
        assert.equal(listeners.get(name), fn)
        listeners.delete(name)
      },
      count() { return listeners.size },
      emit(name, event = {}) { listeners.get(name)?.(event) }
    }
  }
  return {
    ...events(),
    document: { ...events(), hidden: false },
    requestAnimationFrame(fn) { frames.set(id, fn); return id++ },
    cancelAnimationFrame(key) { assert(frames.delete(key)) },
    frames,
    flush(time) {
      assert.equal(frames.size, 1)
      const [key, fn] = frames.entries().next().value
      frames.delete(key)
      fn(time)
    },
    visibility(hidden) {
      this.document.hidden = hidden
      this.document.emit('visibilitychange')
    },
    verify(attached) {
      assert.equal(this.count(), attached ? 2 : 0)
      assert.equal(this.document.count(), attached ? 1 : 0)
    }
  }
}
