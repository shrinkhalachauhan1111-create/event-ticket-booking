import { screen, waitFor, within } from '@testing-library/react'
import { http, HttpResponse } from 'msw'
import { describe, expect, test } from 'vitest'

import type { Event } from '../../api/types'
import { makeEvent, makeUser } from '../../test/fixtures'
import { errorResponse, renderApp } from '../../test/render'
import { server } from '../../test/server'

/** serve a fixed catalogue from the search endpoint and record every query string it receives. */
function serveCatalogue(events: Event[], total = events.length) {
  const queries: URLSearchParams[] = []
  server.use(
    http.get('/api/events/search', ({ request }) => {
      const params = new URL(request.url).searchParams
      queries.push(params)
      return HttpResponse.json({
        items: events,
        total,
        limit: Number(params.get('limit')),
        offset: Number(params.get('offset')),
      })
    }),
  )
  return queries
}

const JAZZ = makeEvent({
  id: 'e1',
  code: 'JAZZ',
  name: 'Jazz Night',
  venue: 'Blue Note',
  price: '1200.00',
})
const FINAL = makeEvent({
  id: 'e2',
  code: 'FINAL',
  name: 'Cup Final',
  category: 'sports',
  seats_available: 0,
})

describe('EventsPage', () => {
  test('lists upcoming events as cards', async () => {
    serveCatalogue([JAZZ, FINAL])
    renderApp('/', { as: makeUser() })

    const card = await screen.findByRole('article', { name: 'Jazz Night' })
    expect(within(card).getByText('Blue Note')).toBeInTheDocument()
    expect(within(card).getByText('₹1,200')).toBeInTheDocument()
    expect(screen.getByRole('article', { name: 'Cup Final' })).toBeInTheDocument()
    expect(screen.getByText(/2 events/i)).toBeInTheDocument()
  })

  test('searches by name as the user types', async () => {
    const queries = serveCatalogue([JAZZ])
    const { user } = renderApp('/', { as: makeUser() })

    await user.type(await screen.findByRole('searchbox', { name: /search events/i }), 'jazz')

    await waitFor(() => expect(queries.at(-1)?.get('q')).toBe('jazz'))
  })

  test('filters by category, venue, dates and price', async () => {
    const queries = serveCatalogue([JAZZ])
    const { user } = renderApp('/', { as: makeUser() })

    await user.click(await screen.findByRole('button', { name: /filters/i }))
    await user.click(screen.getByRole('radio', { name: 'Sports' }))
    await user.type(screen.getByLabelText(/venue/i), 'Stadium')
    await user.type(screen.getByLabelText(/^from$/i), '2027-02-01')
    await user.type(screen.getByLabelText(/^to$/i), '2027-02-28')
    await user.type(screen.getByLabelText(/min price/i), '100')
    await user.type(screen.getByLabelText(/max price/i), '900')

    await waitFor(() =>
      expect(Object.fromEntries(queries.at(-1) ?? [])).toMatchObject({
        category: 'sports',
        venue: 'Stadium',
        date_from: '2027-02-01',
        date_to: '2027-02-28',
        price_min: '100',
        price_max: '900',
      }),
    )
  })

  test('explains an empty result and offers to clear the filters', async () => {
    const queries = serveCatalogue([])
    const { user } = renderApp('/', { as: makeUser() })

    await user.type(await screen.findByRole('searchbox', { name: /search events/i }), 'opera')
    await user.click(await screen.findByRole('button', { name: /clear filters/i }))

    expect(screen.getByRole('searchbox', { name: /search events/i })).toHaveValue('')
    await waitFor(() => expect(queries.at(-1)?.has('q')).toBe(false))
  })

  test('shows a retryable error when events cannot be loaded', async () => {
    server.use(
      http.get('/api/events/search', () => errorResponse(500, 'HTTP_ERROR', 'Server exploded')),
    )
    const { user } = renderApp('/', { as: makeUser() })

    expect(await screen.findByRole('alert')).toHaveTextContent(/couldn't load events/i)

    serveCatalogue([JAZZ])
    await user.click(screen.getByRole('button', { name: /try again/i }))
    expect(await screen.findByRole('article', { name: 'Jazz Night' })).toBeInTheDocument()
  })

  test('pages through long result lists', async () => {
    const queries = serveCatalogue([JAZZ], 30)
    const { user } = renderApp('/', { as: makeUser() })

    expect(await screen.findByText(/showing 1–12 of 30/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /previous/i })).toBeDisabled()
    await user.click(screen.getByRole('button', { name: /next/i }))

    await waitFor(() => expect(queries.at(-1)?.get('offset')).toBe('12'))
  })
})
