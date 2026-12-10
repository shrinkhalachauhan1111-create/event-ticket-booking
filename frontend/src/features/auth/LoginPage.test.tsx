import { screen, waitFor } from '@testing-library/react'
import { http, HttpResponse } from 'msw'
import { describe, expect, test } from 'vitest'

import { TOKEN_KEY } from '../../api/client'
import { makeUser } from '../../test/fixtures'
import { errorResponse, renderApp } from '../../test/render'
import { server } from '../../test/server'

function stubHome() {
  server.use(
    http.get('/api/events/search', () =>
      HttpResponse.json({ items: [], total: 0, limit: 12, offset: 0 }),
    ),
  )
}

describe('LoginPage', () => {
  test('explains what is missing before calling the api', async () => {
    const { user } = renderApp('/login')

    await user.click(await screen.findByRole('button', { name: /log in/i }))

    expect(await screen.findByText(/enter a valid email/i)).toBeInTheDocument()
    expect(screen.getByText(/enter your password/i)).toBeInTheDocument()
  })

  test('logs in, remembers the token and goes to the events page', async () => {
    stubHome()
    server.use(
      http.post('/api/auth/login', () =>
        HttpResponse.json({ access_token: 'tok-123', token_type: 'bearer', user: makeUser() }),
      ),
      http.get('/api/auth/me', () => HttpResponse.json(makeUser())),
    )
    const { user, router } = renderApp('/login')

    await user.type(await screen.findByLabelText(/email/i), 'asha@example.com')
    await user.type(screen.getByLabelText(/password/i), 'pa55word')
    await user.click(screen.getByRole('button', { name: /log in/i }))

    await waitFor(() => expect(router.state.location.pathname).toBe('/'))
    expect(localStorage.getItem(TOKEN_KEY)).toBe('tok-123')
  })

  test('shows the server message when the credentials are wrong', async () => {
    server.use(
      http.post('/api/auth/login', () =>
        errorResponse(401, 'INVALID_CREDENTIALS', 'Invalid email or password.'),
      ),
    )
    const { user } = renderApp('/login')

    await user.type(await screen.findByLabelText(/email/i), 'asha@example.com')
    await user.type(screen.getByLabelText(/password/i), 'wrong-pass1')
    await user.click(screen.getByRole('button', { name: /log in/i }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Invalid email or password.')
    expect(localStorage.getItem(TOKEN_KEY)).toBeNull()
  })

  test('sends already-logged-in users straight to the events page', async () => {
    stubHome()
    const { router } = renderApp('/login', { as: makeUser() })

    await waitFor(() => expect(router.state.location.pathname).toBe('/'))
  })
})
