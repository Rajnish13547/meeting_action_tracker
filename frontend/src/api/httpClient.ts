// The only module that talks HTTP (constitution principle II).
import { getPersonName } from '../lib/personSession'
import { ApiError, type FieldProblem } from './errors'

const BASE_URL: string = import.meta.env.VITE_API_BASE_URL || '/api'

export interface RequestOptions {
  method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE'
  body?: unknown
  query?: Record<string, string>
  signal?: AbortSignal | undefined
}

function buildUrl(path: string, query: Record<string, string> = {}): string {
  const url = new URL(`${BASE_URL.replace(/\/$/, '')}${path}`, window.location.origin)
  for (const [key, value] of Object.entries(query)) url.searchParams.set(key, value)
  return url.toString()
}

interface ErrorPayload {
  error?: { code?: string; message?: string; details?: FieldProblem[] }
}

async function toApiError(response: Response): Promise<ApiError> {
  const payload = (await response.json().catch(() => null)) as ErrorPayload | null
  const error = payload?.error
  return new ApiError(
    response.status,
    error?.code ?? 'UNEXPECTED_ERROR',
    error?.message ?? 'The shared workspace returned an unexpected response.',
    error?.details ?? [],
  )
}

export async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { method = 'GET', body, query, signal } = options
  const headers: Record<string, string> = { Accept: 'application/json' }
  const name = getPersonName()
  // Header values cannot carry every character, so the name is percent-encoded.
  if (name) headers['X-Person-Name'] = encodeURIComponent(name)
  if (body !== undefined) headers['Content-Type'] = 'application/json'

  let response: Response
  try {
    response = await fetch(buildUrl(path, query), {
      method,
      headers,
      body: body === undefined ? null : JSON.stringify(body),
      signal: signal ?? null,
    })
  } catch (cause) {
    if (signal?.aborted) throw cause
    throw new ApiError(0, 'NETWORK_ERROR', 'The shared workspace cannot be reached.')
  }

  if (!response.ok) throw await toApiError(response)
  if (response.status === 204) return undefined as T
  try {
    return (await response.json()) as T
  } catch {
    throw new ApiError(
      response.status,
      'UNEXPECTED_ERROR',
      'The shared workspace returned an unexpected response.',
    )
  }
}
