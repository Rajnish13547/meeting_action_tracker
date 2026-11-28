export const PERSON_COLORS = ['indigo', 'rose', 'gold', 'teal'] as const
export type PersonColor = (typeof PERSON_COLORS)[number]

/** The same name always gets the same accent color. */
export function personColor(name: string): PersonColor {
  let hash = 0
  for (const char of name) hash = (hash * 31 + (char.codePointAt(0) ?? 0)) >>> 0
  return PERSON_COLORS[hash % PERSON_COLORS.length] ?? 'teal'
}

export function initial(name: string): string {
  return (Array.from(name.trim())[0] ?? '?').toLocaleUpperCase()
}
