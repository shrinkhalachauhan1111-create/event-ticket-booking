import { http, HttpResponse } from 'msw'
import { describe, expect, test } from 'vitest'

import { server } from '../test/server'
import { ApiError, TOKEN_KEY, apiFetch } from './client'

describe('apiFetch', () => {
  test('sends json with the stored bearer token and parses the response', async () => {
    localStorage.setItem(TOKEN_KEY, 'abc')
    let seen: { auth: string | null; type: string | null; body: unknown } | undefined
    server.use(
      http.post('/api/things', async ({ request }) => {
        seen = {
          auth: request.headers.get('Authorization'),
          type: request.headers.get('Content-Type'),
          body: await request.json(),
        }
        return HttpResponse.json({ ok: true }, { status: 201 })
      }),
    )

    const result = await apiFetch<{ ok: boolean }>('/api/things', {
      method: 'POST',
      body: { a: 1 },
    })

    expect(result).toEqual({ ok: true })
    expect(seen).toEqual({ auth: 'Bearer abc', type: 'application/json', body: { a: 1 } })
  })

  test('omits the authorization header when logged out', async () => {
    let auth: string | null = 'unset'
    server.use(
      http.get('/api/things', ({ request }) => {
        auth = request.headers.get('Authorization')
        return HttpResponse.json([])
      }),
    )

    await apiFetch('/api/things')

    expect(auth).toBeNull()
  })

  test('turns the api error contract into an ApiError', async () => {
    server.use(
      http.post('/api/things', () =>
        HttpResponse.json(
          {
            error: {
              code: 'INSUFFICIENT_SEATS',
              message: 'Only 2 left',
              details: { available: 2 },
            },
          },
          { status: 409 },
        ),
      ),
    )

    const error = await apiFetch('/api/things', { method: 'POST' }).catch((e: unknown) => e)

    expect(error).toBeInstanceOf(ApiError)
    expect(error).toMatchObject({
      status: 409,
      code: 'INSUFFICIENT_SEATS',
      message: 'Only 2 left',
      details: { available: 2 },
    })
  })

  test('maps validation details to a field -> message lookup', async () => {
    server.use(
      http.post('/api/things', () =>
        HttpResponse.json(
          {
            error: {
              code: 'VALIDATION_ERROR',
              message: 'invalid',
              details: [{ field: 'email', message: 'bad email' }],
            },
          },
          { status: 422 },
        ),
      ),
    )

    const error = (await apiFetch('/api/things', { method: 'POST' }).catch(
      (e: unknown) => e,
    )) as ApiError

    expect(error.fieldErrors()).toEqual({ email: 'bad email' })
  })

  test('copes with non-json error bodies', async () => {
    server.use(http.get('/api/things', () => new HttpResponse('Bad gateway', { status: 502 })))

    await expect(apiFetch('/api/things')).rejects.toMatchObject({ status: 502, code: 'HTTP_ERROR' })
  })

  test('reports network failures as an ApiError', async () => {
    server.use(http.get('/api/things', () => HttpResponse.error()))

    await expect(apiFetch('/api/things')).rejects.toMatchObject({
      status: 0,
      code: 'NETWORK_ERROR',
    })
  })

  test('returns undefined for 204 responses', async () => {
    server.use(http.delete('/api/things/1', () => new HttpResponse(null, { status: 204 })))

    await expect(apiFetch('/api/things/1', { method: 'DELETE' })).resolves.toBeUndefined()
  })
})
