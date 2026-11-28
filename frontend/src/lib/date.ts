// Dates are "YYYY-MM-DD" strings in the device's local calendar. They are never converted
// through UTC, which could move a meeting to the neighbouring day (research.md section 14).

export interface YearMonth {
  year: number
  /** 1 to 12 */
  month: number
}

export interface CalendarDay {
  iso: string
  day: number
  inMonth: boolean
}

const MONTH_NAMES = [
  'January',
  'February',
  'March',
  'April',
  'May',
  'June',
  'July',
  'August',
  'September',
  'October',
  'November',
  'December',
]

const MIN_YEAR = 1
const MAX_YEAR = 9999

const pad = (value: number, length = 2) => String(value).padStart(length, '0')

/** Builds a local date. `setFullYear` avoids the 1900 offset for years below 100. */
function localDate(year: number, month: number, day: number): Date {
  const date = new Date(2000, 0, 1)
  date.setFullYear(year, month - 1, day)
  return date
}

export function toIsoDate(date: Date): string {
  return `${pad(date.getFullYear(), 4)}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
}

export function todayIso(now: Date = new Date()): string {
  return toIsoDate(now)
}

export function parseIsoDate(value: string): (YearMonth & { day: number }) | null {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value)
  if (!match) return null
  const [year, month, day] = [Number(match[1]), Number(match[2]), Number(match[3])]
  if (year < MIN_YEAR || toIsoDate(localDate(year, month, day)) !== value) return null
  return { year, month, day }
}

export function currentMonth(now: Date = new Date()): YearMonth {
  return { year: now.getFullYear(), month: now.getMonth() + 1 }
}

export function parseMonthParam(value: string | null, fallback: YearMonth): YearMonth {
  const match = /^(\d{4})-(\d{2})$/.exec(value ?? '')
  if (!match) return fallback
  const [year, month] = [Number(match[1]), Number(match[2])]
  return year >= MIN_YEAR && month >= 1 && month <= 12 ? { year, month } : fallback
}

export function formatMonthParam({ year, month }: YearMonth): string {
  return `${pad(year, 4)}-${pad(month)}`
}

export function addMonths({ year, month }: YearMonth, amount: number): YearMonth {
  const index = year * 12 + (month - 1) + amount
  const clamped = Math.min(Math.max(index, MIN_YEAR * 12), MAX_YEAR * 12 + 11)
  return { year: Math.floor(clamped / 12), month: (clamped % 12) + 1 }
}

export function monthRange({ year, month }: YearMonth): { from: string; to: string } {
  return {
    from: toIsoDate(localDate(year, month, 1)),
    to: toIsoDate(localDate(year, month + 1, 0)),
  }
}

/** Sunday-first weeks covering the month, including the neighbouring days that fill them. */
export function monthGrid({ year, month }: YearMonth): CalendarDay[][] {
  const leading = localDate(year, month, 1).getDay()
  const daysInMonth = localDate(year, month + 1, 0).getDate()
  const cells = Math.ceil((leading + daysInMonth) / 7) * 7

  const weeks: CalendarDay[][] = []
  for (let index = 0; index < cells; index += 1) {
    const date = localDate(year, month, index - leading + 1)
    if (index % 7 === 0) weeks.push([])
    weeks[weeks.length - 1]?.push({
      iso: toIsoDate(date),
      day: date.getDate(),
      inMonth: date.getMonth() === month - 1,
    })
  }
  return weeks
}

export function formatMonthTitle({ year, month }: YearMonth): string {
  return `${MONTH_NAMES[month - 1]} ${year}`
}

/** "10 September 2026" */
export function formatLongDate(iso: string): string {
  const parsed = parseIsoDate(iso)
  return parsed ? `${parsed.day} ${formatMonthTitle(parsed)}` : iso
}
