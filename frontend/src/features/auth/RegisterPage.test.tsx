import { screen, waitFor } from '@testing-library/react'
import { http, HttpResponse } from 'msw'
import { describe, expect, test } from 'vitest'

import { TOKEN_KEY } from '../../api/client'
import { makeUser } from '../../test/fixtures'
import { errorResponse, renderApp } from '../../test/render'
import { server } from '../../test/server'

async function fillForm(user: ReturnType<typeof renderApp>['user'], password = 'pa55word') {
  await user.type(await screen.findByLabelText(/full name/i), 'Asha Rao')
  await user.type(screen.getByLabelText(/email/i), 'asha@example.com')
  await user.type(screen.getByLabelText(/^password/i), password)
}

describe('RegisterPage', () => {
  test('applies the same password rules as the api', async () => {
    const { user } = renderApp('/register')

    await fillForm(user, 'lettersonly')
    await user.click(screen.getByRole('button', { name: /create account/i }))

    expect(await screen.findByText(/at least one letter and one digit/i)).toBeInTheDocument()
  })

  test('creates the account, logs in and goes to the events page', async () => {
    let registered: unknown
    server.use(
      http.post('/api/auth/register', async ({ request }) => {
        registered = await request.json()
        return HttpResponse.json(makeUser(), { status: 201 })
      }),
      http.post('/api/auth/login', () =>
        HttpResponse.json({ access_token: 'new-tok', token_type: 'bearer', user: makeUser() }),
      ),
      http.get('/api/auth/me', () => HttpResponse.json(makeUser())),
      http.get('/api/events/search', () =>
        HttpResponse.json({ items: [], total: 0, limit: 12, offset: 0 }),
      ),
    )
    const { user, router } = renderApp('/register')

    await fillForm(user)
    await user.click(screen.getByRole('button', { name: /create account/i }))

    await waitFor(() => expect(router.state.location.pathname).toBe('/'))
    expect(registered).toEqual({
      full_name: 'Asha Rao',
      email: 'asha@example.com',
      password: 'pa55word',
    })
    expect(localStorage.getItem(TOKEN_KEY)).toBe('new-tok')
  })

  test('shows a taken email next to the email field', async () => {
    server.use(
      http.post('/api/auth/register', () =>
        errorResponse(409, 'EMAIL_TAKEN', 'An account with this email already exists.'),
      ),
    )
    const { user } = renderApp('/register')

    await fillForm(user)
    await user.click(screen.getByRole('button', { name: /create account/i }))

    expect(
      await screen.findByText('An account with this email already exists.'),
    ).toBeInTheDocument()
    expect(screen.getByLabelText(/email/i)).toHaveAttribute('aria-invalid', 'true')
  })

  test('maps server-side validation errors onto the matching fields', async () => {
    server.use(
      http.post('/api/auth/register', () =>
        errorResponse(422, 'VALIDATION_ERROR', 'The request contains invalid fields.', [
          { field: 'email', message: 'value is not a valid email address' },
        ]),
      ),
    )
    const { user } = renderApp('/register')

    await fillForm(user)
    await user.click(screen.getByRole('button', { name: /create account/i }))

    expect(await screen.findByText('value is not a valid email address')).toBeInTheDocument()
  })

  test('shows unexpected failures in an alert', async () => {
    server.use(http.post('/api/auth/register', () => HttpResponse.error()))
    const { user } = renderApp('/register')

    await fillForm(user)
    await user.click(screen.getByRole('button', { name: /create account/i }))

    expect(await screen.findByRole('alert')).toHaveTextContent(/could not reach the server/i)
  })
})
