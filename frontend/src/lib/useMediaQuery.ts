import { useCallback, useSyncExternalStore } from 'react'

/** Screens at this width or narrower use the phone layout (matches the CSS breakpoint). */
export const NARROW_QUERY = '(max-width: 720px)'

export function useMediaQuery(query: string): boolean {
  const subscribe = useCallback(
    (onChange: () => void) => {
      const list = window.matchMedia(query)
      list.addEventListener('change', onChange)
      return () => list.removeEventListener('change', onChange)
    },
    [query],
  )
  return useSyncExternalStore(subscribe, () => window.matchMedia(query).matches)
}
