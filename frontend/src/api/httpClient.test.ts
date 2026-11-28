import { http, HttpResponse } from 'msw'
import { describe, expect, it } from 'vitest'

import { setPersonName } from '../lib/personSession'
import { server } from '../test/server'
import { ApiError } from './errors'
import { request } from './httpClient'

describe('httpClient', () => {
  it('sends the current name percent-encoded', async () => {
    let received: string | null = null
    server.use(
      http.get('*/api/ping', ({ request: sent }) => {
        received = sent.headers.get('X-Person-Name')
        return HttpResponse.json({ ok: true })
      }),
    )
    setPersonName('Zoë रवि %')

    await expect(request('/ping')).resolves.toEqual({ ok: true })

    expect(received).toBe(encodeURIComponent('Zoë रवि %'))
  })

  it('sends no name header before a name is entered', async () => {
    let hasHeader = true
    server.use(
      http.get('*/api/ping', ({ request: sent }) => {
        hasHeader = sent.headers.has('X-Person-Name')
        return HttpResponse.json({})
      }),
    )

    await request('/ping')

    expect(hasHeader).toBe(false)
  })

  it('sends query values and a JSON body, and accepts an empty 204 response', async () => {
    let seen: unknown
    server.use(
      http.put('*/api/things', async ({ request: sent }) => {
        seen = { url: new URL(sent.url).search, body: await sent.json() }
        return new HttpResponse(null, { status: 204 })
      }),
    )

    await expect(
      request('/things', { method: 'PUT', query: { from: '2026-09-01' }, body: { a: 1 } }),
    ).resolves.toBeUndefined()

    expect(seen).toEqual({ url: '?from=2026-09-01', body: { a: 1 } })
  })

  it('turns the error shape into an ApiError', async () => {
    server.use(
      http.get('*/api/ping', () =>
        HttpResponse.json(
          {
            error: {
              code: 'VALIDATION_ERROR',
              message: 'Missing.',
              details: [{ field: 'title', message: 'A title is required.' }],
            },
          },
          { status: 422 },
        ),
      ),
    )

    const error = await request('/ping').catch((caught: unknown) => caught)

    expect(error).toBeInstanceOf(ApiError)
    expect(error).toMatchObject({ status: 422, code: 'VALIDATION_ERROR' })
    expect((error as ApiError).fieldMessage('title')).toBe('A title is required.')
  })

  it('reports a response without the error shape', async () => {
    server.use(http.get('*/api/ping', () => new HttpResponse('Bad gateway', { status: 502 })))

    await expect(request('/ping')).rejects.toMatchObject({ status: 502, code: 'UNEXPECTED_ERROR' })
  })

  it('reports a network failure', async () => {
    server.use(http.get('*/api/ping', () => HttpResponse.error()))

    await expect(request('/ping')).rejects.toMatchObject({ status: 0, code: 'NETWORK_ERROR' })
  })
})
