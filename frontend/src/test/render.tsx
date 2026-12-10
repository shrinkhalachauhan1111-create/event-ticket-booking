import { QueryClient } from '@tanstack/react-query'
import { render } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { http, HttpResponse } from 'msw'
import { RouterProvider, createMemoryRouter } from 'react-router'

import { TOKEN_KEY } from '../api/client'
import type { User } from '../api/types'
import { AppProviders } from '../AppProviders'
import { routes } from '../routes/routes'
import { server } from './server'

interface Options {
  /** log this user in before rendering (token in storage + GET /me handler) */
  as?: User
}

/** render the real route tree at a path, with fresh providers, like the browser would. */
export function renderApp(path: string, { as }: Options = {}) {
  if (as) {
    localStorage.setItem(TOKEN_KEY, 'test-token')
    server.use(http.get('/api/auth/me', () => HttpResponse.json(as)))
  }
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  })
  const router = createMemoryRouter(routes, { initialEntries: [path] })
  const view = render(
    <AppProviders queryClient={queryClient}>
      <RouterProvider router={router} />
    </AppProviders>,
  )
  return { ...view, router, user: userEvent.setup() }
}

export function errorResponse(
  status: number,
  code: string,
  message: string,
  details: unknown = null,
) {
  return HttpResponse.json({ error: { code, message, details } }, { status })
}
