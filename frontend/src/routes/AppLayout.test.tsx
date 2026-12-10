import { screen, within } from '@testing-library/react'
import { http, HttpResponse } from 'msw'
import { expect, test } from 'vitest'

import { makeUser } from '../test/fixtures'
import { renderApp } from '../test/render'
import { server } from '../test/server'

test('the mobile menu opens, navigates and closes', async () => {
  server.use(http.get('/api/bookings/me', () => HttpResponse.json([])))
  const { user, router } = renderApp('/unknown-page', { as: makeUser({ role: 'admin' }) })

  expect(await screen.findByText(/page not found/i)).toBeInTheDocument()
  await user.click(screen.getByRole('button', { name: /open menu/i }))
  const menu = screen.getByRole('navigation', { name: /mobile/i })
  expect(within(menu).getByRole('link', { name: 'Admin' })).toBeInTheDocument()
  await user.click(within(menu).getByRole('link', { name: 'My bookings' }))

  expect(router.state.location.pathname).toBe('/bookings')
  expect(screen.queryByRole('navigation', { name: /mobile/i })).not.toBeInTheDocument()
})
