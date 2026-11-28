// Form convenience only. Whether two spellings are the same person is decided by the backend
// (spec FR-005), so the browser compares exact text after tidying spaces and nothing more.

export function tidyName(raw: string): string {
  return raw.split(/\s+/).filter(Boolean).join(' ')
}

export function isAlreadyListed(names: readonly string[], candidate: string): boolean {
  const tidied = tidyName(candidate)
  return names.some((name) => tidyName(name) === tidied)
}
