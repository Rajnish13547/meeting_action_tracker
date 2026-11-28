// The only thing MAT keeps in the browser: the current name, for this browser session
// (spec FR-003, constitution principle V).
const STORAGE_KEY = 'mat.personName'

type Listener = () => void
const listeners = new Set<Listener>()

function notify() {
  for (const listener of listeners) listener()
}

export function getPersonName(): string | null {
  return window.sessionStorage.getItem(STORAGE_KEY)
}

export function setPersonName(name: string): void {
  window.sessionStorage.setItem(STORAGE_KEY, name)
  notify()
}

export function clearPersonName(): void {
  window.sessionStorage.removeItem(STORAGE_KEY)
  notify()
}

export function subscribePersonName(listener: Listener): () => void {
  listeners.add(listener)
  return () => {
    listeners.delete(listener)
  }
}
