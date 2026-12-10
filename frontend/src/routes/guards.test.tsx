import { screen, waitFor } from '@testing-library/react'
import { http, HttpResponse } from 'msw'
import { beforeEach, describe, expect, test } from 'vitest'

import { TOKEN_KEY } from '../api/client'
import { makeUser } from '../test/fixtures'
import { renderApp } from '../test/render'
import { server } from '../test/server'

beforeEach(() => {
  server.use(
    http.get('/api/events/search', () =>
      HttpResponse.json({ items: [], total: 0, limit: 12, offset: 0 }),
    ),
    http.get('/api/events', () => HttpResponse.json([])),
    http.get('/api/bookings/me', () => HttpResponse.json([])),
  )
})

describe('route guards', () => {
  test('visitors are sent to the login page', async () => {
    const { router } = renderApp('/bookings')

    await waitFor(() => expect(router.state.location.pathname).toBe('/login'))
  })

  test('an expired session logs the user out', async () => {
    localStorage.setItem(TOKEN_KEY, 'stale')
    server.use(
      http.get('/api/auth/me', () =>
        HttpResponse.json(
          { error: { code: 'UNAUTHORIZED', message: 'expired', details: null } },
          { status: 401 },
        ),
      ),
    )
    const { router } = renderApp('/')

    await waitFor(() => expect(router.state.location.pathname).toBe('/login'))
    expect(localStorage.getItem(TOKEN_KEY)).toBeNull()
  })

  test('regular users cannot open the admin area', async () => {
    const { router } = renderApp('/admin', { as: makeUser({ role: 'user' }) })

    await waitFor(() => expect(router.state.location.pathname).toBe('/'))
  })

  test('admins can open the admin area and see its link', async () => {
    const { router } = renderApp('/admin', { as: makeUser({ role: 'admin' }) })

    expect(await screen.findByRole('link', { name: /admin/i })).toBeInTheDocument()
    expect(router.state.location.pathname).toBe('/admin')
  })

  test('the admin link is hidden from regular users', async () => {
    renderApp('/', { as: makeUser({ role: 'user', full_name: 'Asha Rao' }) })

    expect(await screen.findByText('Asha Rao')).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: /admin/i })).not.toBeInTheDocument()
  })

  test('logging out forgets the token and returns to login', async () => {
    const { user, router } = renderApp('/', { as: makeUser() })

    await user.click(await screen.findByRole('button', { name: /log out/i }))

    await waitFor(() => expect(router.state.location.pathname).toBe('/login'))
    expect(localStorage.getItem(TOKEN_KEY)).toBeNull()
  })
})
