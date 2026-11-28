// jsdom has no layout, so tests choose whether the screen counts as narrow.
let narrow = false
const listeners = new Set<() => void>()

export function setNarrow(value: boolean): void {
  narrow = value
  for (const listener of listeners) listener()
}

export function installMatchMedia(): void {
  Object.defineProperty(window, 'matchMedia', {
    configurable: true,
    writable: true,
    value: (query: string) => ({
      media: query,
      get matches() {
        return narrow
      },
      addEventListener: (_: string, listener: () => void) => listeners.add(listener),
      removeEventListener: (_: string, listener: () => void) => listeners.delete(listener),
    }),
  })
}
