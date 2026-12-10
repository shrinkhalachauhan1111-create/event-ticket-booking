import { screen, waitFor, within } from '@testing-library/react'
import { http, HttpResponse } from 'msw'
import { describe, expect, test } from 'vitest'

import type { Booking } from '../../api/types'
import { makeBooking, makeUser } from '../../test/fixtures'
import { errorResponse, renderApp } from '../../test/render'
import { server } from '../../test/server'

function serveBookings(bookings: Booking[]) {
  server.use(http.get('/api/bookings/me', () => HttpResponse.json(bookings)))
}

const ACTIVE = makeBooking({
  id: 'b1',
  tickets: 2,
  total_price: '2998.00',
  can_cancel: true,
  event: { ...makeBooking().event, name: 'Jazz Night' },
})
const PAST = makeBooking({
  id: 'b2',
  can_cancel: false,
  event: { ...makeBooking().event, name: 'Old Show' },
})
const CANCELLED = makeBooking({
  id: 'b3',
  status: 'cancelled',
  cancelled_at: '2027-01-11T09:00:00Z',
  can_cancel: false,
  event: { ...makeBooking().event, name: 'Dropped Gig' },
})

function cancelButtonFor(name: string) {
  return within(screen.getByRole('article', { name })).queryByRole('button', {
    name: /cancel booking/i,
  })
}

describe('MyBookingsPage', () => {
  test('lists my bookings with tickets, total and status', async () => {
    serveBookings([ACTIVE, CANCELLED])
    renderApp('/bookings', { as: makeUser() })

    const active = await screen.findByRole('article', { name: 'Jazz Night' })
    expect(within(active).getByText(/2 tickets/i)).toBeInTheDocument()
    expect(within(active).getByText('₹2,998')).toBeInTheDocument()
    expect(within(active).getByText('Confirmed')).toBeInTheDocument()
    expect(
      within(screen.getByRole('article', { name: 'Dropped Gig' })).getByText('Cancelled'),
    ).toBeInTheDocument()
  })

  test('offers cancel only for bookings that can still be cancelled', async () => {
    serveBookings([ACTIVE, PAST, CANCELLED])
    renderApp('/bookings', { as: makeUser() })

    await screen.findByRole('article', { name: 'Jazz Night' })
    expect(cancelButtonFor('Jazz Night')).toBeInTheDocument()
    expect(cancelButtonFor('Old Show')).not.toBeInTheDocument()
    expect(cancelButtonFor('Dropped Gig')).not.toBeInTheDocument()
  })

  test('cancels after confirmation and shows the new status', async () => {
    serveBookings([ACTIVE])
    let cancelled = false
    server.use(
      http.post('/api/bookings/b1/cancel', () => {
        cancelled = true
        const updated = {
          ...ACTIVE,
          status: 'cancelled',
          can_cancel: false,
          cancelled_at: '2027-01-12T00:00:00Z',
        }
        serveBookings([updated as Booking])
        return HttpResponse.json(updated)
      }),
    )
    const { user } = renderApp('/bookings', { as: makeUser() })

    await user.click(await screen.findByRole('button', { name: /cancel booking/i }))
    const dialog = await screen.findByRole('dialog', { name: /cancel this booking/i })
    expect(cancelled).toBe(false) // nothing happens until the user confirms
    await user.click(within(dialog).getByRole('button', { name: /yes, cancel/i }))

    expect(await screen.findByText(/booking cancelled/i)).toBeInTheDocument()
    await waitFor(() =>
      expect(
        within(screen.getByRole('article', { name: 'Jazz Night' })).getByText('Cancelled'),
      ).toBeInTheDocument(),
    )
    expect(cancelled).toBe(true)
  })

  test('explains a refused cancellation', async () => {
    serveBookings([ACTIVE])
    server.use(
      http.post('/api/bookings/b1/cancel', () =>
        errorResponse(409, 'EVENT_STARTED', 'This event has already started.'),
      ),
    )
    const { user } = renderApp('/bookings', { as: makeUser() })

    await user.click(await screen.findByRole('button', { name: /cancel booking/i }))
    const dialog = await screen.findByRole('dialog')
    await user.click(within(dialog).getByRole('button', { name: /yes, cancel/i }))

    expect(await within(dialog).findByRole('alert')).toHaveTextContent(
      'This event has already started.',
    )
  })

  test('points new users to the events page when they have no bookings', async () => {
    serveBookings([])
    renderApp('/bookings', { as: makeUser() })

    expect(await screen.findByText(/no bookings yet/i)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /browse events/i })).toHaveAttribute('href', '/')
  })
})
