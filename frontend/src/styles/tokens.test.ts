/** The measurable parts of the appearance requirement (spec FR-034). */
import { readFileSync } from 'node:fs'
import path from 'node:path'

import { describe, expect, it } from 'vitest'

const read = (file: string) => readFileSync(path.resolve(import.meta.dirname, file), 'utf8')

const tokens = read('tokens.css')
const globalStyles = read('global.css')
const shellStyles = read('../components/shell.module.css')

/** A custom property's value, ignoring spacing and letter case. */
function variable(css: string, name: string): string | undefined {
  const match = new RegExp(`${name}\\s*:\\s*([^;]+);`).exec(css)
  return match?.[1]?.replace(/\s+/g, '').toLowerCase()
}

/** The declarations of the first rule written for exactly this selector. */
function rule(css: string, selector: string): string {
  const escaped = selector.replace(/\./g, '\\.')
  return new RegExp(`(?:^|\\n)\\s*${escaped}\\s*\\{([^}]*)\\}`).exec(css)?.[1] ?? ''
}

/** Relative luminance of a six-digit hex color (WCAG 2). */
function luminance(hex: string): number {
  const [red = 0, green = 0, blue = 0] = [1, 3, 5].map((start) => {
    const channel = Number.parseInt(hex.slice(start, start + 2), 16) / 255
    return channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4
  })
  return 0.2126 * red + 0.7152 * green + 0.0722 * blue
}

describe('appearance', () => {
  it.each([
    ['--bg', '#f3f5f9'],
    ['--brand', '#2c6e8e'],
    ['--border', '#e3e7f0'],
    ['--radius', '14px'],
    ['--shadow', '01px2pxrgba(20,30,50,0.04),06px16pxrgba(20,30,50,0.06)'],
  ])('sets %s to the specified value', (name, value) => {
    expect(variable(tokens, name)).toBe(value)
  })

  it('draws cards with the rounded corners, border, and shadow', () => {
    const card = rule(globalStyles, '.card')
    expect(card).toContain('border: 1px solid var(--border)')
    expect(card).toContain('border-radius: var(--radius)')
    expect(card).toContain('box-shadow: var(--shadow)')
  })

  it('uses the system font stack', () => {
    expect(globalStyles).toContain(
      "font-family: -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
    )
  })

  it('gives page content 32px of padding, and 12px at the sides on narrow screens', () => {
    expect(rule(shellStyles, '.content')).toContain('padding: 32px')
    expect(shellStyles).toContain('padding: 18px 12px calc(var(--bottom-nav-height) + 24px)')
  })

  it('keeps faint text readable on the page background', () => {
    const [text, background] = [variable(tokens, '--ink-faint'), variable(tokens, '--bg')]
    const ratio = (luminance(background ?? '') + 0.05) / (luminance(text ?? '') + 0.05)
    expect(ratio).toBeGreaterThanOrEqual(4.5)
  })
})
