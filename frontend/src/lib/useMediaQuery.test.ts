import { act, renderHook } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { setNarrow } from '../test/viewport'
import { NARROW_QUERY, useMediaQuery } from './useMediaQuery'

describe('useMediaQuery', () => {
  it('uses the same 720px breakpoint as the style sheets', () => {
    expect(NARROW_QUERY).toBe('(max-width: 720px)')
  })

  it('follows the screen as its width changes', () => {
    const { result } = renderHook(() => useMediaQuery(NARROW_QUERY))
    expect(result.current).toBe(false)

    act(() => setNarrow(true))
    expect(result.current).toBe(true)

    act(() => setNarrow(false))
    expect(result.current).toBe(false)
  })
})
