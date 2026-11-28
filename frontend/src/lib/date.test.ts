import { describe, expect, it } from 'vitest'

import {
  addMonths,
  formatLongDate,
  formatMonthParam,
  formatMonthTitle,
  monthGrid,
  monthRange,
  parseIsoDate,
  parseMonthParam,
  todayIso,
  toIsoDate,
} from './date'

describe('date utilities', () => {
  it('builds a Sunday-first grid for September 2026', () => {
    const weeks = monthGrid({ year: 2026, month: 9 })

    expect(weeks).toHaveLength(5)
    expect(weeks.every((week) => week.length === 7)).toBe(true)
    expect(weeks[0]?.map((day) => day.day)).toEqual([30, 31, 1, 2, 3, 4, 5])
    expect(weeks[0]?.map((day) => day.inMonth)).toEqual([
      false,
      false,
      true,
      true,
      true,
      true,
      true,
    ])
    expect(weeks[4]?.[6]).toEqual({ iso: '2026-10-03', day: 3, inMonth: false })
  })

  it('never shifts a day when formatting local dates', () => {
    expect(toIsoDate(new Date(2026, 8, 10, 0, 0))).toBe('2026-09-10')
    expect(toIsoDate(new Date(2026, 8, 10, 23, 59))).toBe('2026-09-10')
    expect(todayIso(new Date(2026, 0, 1, 0, 30))).toBe('2026-01-01')
    expect(formatLongDate('2026-09-10')).toBe('10 September 2026')
  })

  it('gives the first and last day of a month, including leap February', () => {
    expect(monthRange({ year: 2028, month: 2 })).toEqual({ from: '2028-02-01', to: '2028-02-29' })
    expect(monthRange({ year: 2026, month: 12 })).toEqual({ from: '2026-12-01', to: '2026-12-31' })
  })

  it('moves across year boundaries and stops at the limits', () => {
    expect(addMonths({ year: 2026, month: 12 }, 1)).toEqual({ year: 2027, month: 1 })
    expect(addMonths({ year: 2026, month: 1 }, -1)).toEqual({ year: 2025, month: 12 })
    expect(addMonths({ year: 1, month: 1 }, -1)).toEqual({ year: 1, month: 1 })
    expect(addMonths({ year: 9999, month: 12 }, 1)).toEqual({ year: 9999, month: 12 })
  })

  it('handles years below 100 without adding 1900', () => {
    expect(monthRange({ year: 99, month: 1 }).from).toBe('0099-01-01')
    expect(formatMonthTitle({ year: 99, month: 1 })).toBe('January 99')
  })

  it('rejects dates that do not exist', () => {
    expect(parseIsoDate('2026-02-30')).toBeNull()
    expect(parseIsoDate('2026-9-1')).toBeNull()
    expect(parseIsoDate('2026-09-10')).toEqual({ year: 2026, month: 9, day: 10 })
  })

  it('falls back for a missing or invalid month parameter', () => {
    const fallback = { year: 2026, month: 11 }
    for (const bad of [null, '', '2026', '2026-13', '2026-00', '0000-01', 'abc']) {
      expect(parseMonthParam(bad, fallback)).toEqual(fallback)
    }
    expect(parseMonthParam('2026-09', fallback)).toEqual({ year: 2026, month: 9 })
    expect(formatMonthParam({ year: 2026, month: 9 })).toBe('2026-09')
  })
})
