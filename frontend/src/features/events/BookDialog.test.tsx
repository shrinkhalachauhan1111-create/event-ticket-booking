import { screen, waitFor, within } from '@testing-library/react'
import { http, HttpResponse } from 'msw'
import { describe, expect, test } from 'vitest'

import { makeBooking, makeEvent, makeUser } from '../../test/fixtures'
import { errorResponse, renderApp } from '../../test/render'
import { server } from '../../test/server'

const EVENT = makeEvent({ id: 'e1', name: 'Jazz Night', price: '1200.00', seats_available: 3 })

function serve(seats: number) {
  server.use(
    http.get('/api/events/search', () =>
      HttpResponse.json({
        items: [{ ...EVENT, seats_available: seats }],
        total: 1,
        limit: 12,
        offset: 0,
      }),
    ),
  )
}

async function openDialog() {
  const view = renderApp('/', { as: makeUser() })
  await view.user.click(await screen.findByRole('button', { name: /book/i }))
  return { ...view, dialog: await screen.findByRole('dialog', { name: /jazz night/i }) }
}

describe('BookDialog', () => {
  test('keeps the ticket count between 1 and the seats left and shows the total', async () => {
    serve(3)
    const { user, dialog } = await openDialog()
    const decrease = within(dialog).getByRole('button', { name: /fewer tickets/i })
    const increase = within(dialog).getByRole('button', { name: /more tickets/i })

    expect(within(dialog).getByText('1')).toBeInTheDocument()
    expect(decrease).toBeDisabled()
    await user.click(increase)
    await user.click(increase)
    expect(increase).toBeDisabled()
    expect(within(dialog).getByText('3')).toBeInTheDocument()
    expect(within(dialog).getByText('₹3,600')).toBeInTheDocument()
  })

  test('books the chosen tickets, confirms and refreshes the seat counts', async () => {
    serve(3)
    let body: unknown
    server.use(
      http.post('/api/events/e1/book', async ({ request }) => {
        body = await request.json()
        serve(1)
        return HttpResponse.json(makeBooking({ tickets: 2 }), { status: 201 })
      }),
    )
    const { user, dialog } = await openDialog()

    await user.click(within(dialog).getByRole('button', { name: /more tickets/i }))
    await user.click(within(dialog).getByRole('button', { name: /confirm booking/i }))

    expect(body).toEqual({ tickets: 2 })
    expect(await screen.findByText(/booked 2 tickets/i)).toBeInTheDocument()
    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    expect(await screen.findByText('1 seat left')).toBeInTheDocument()
  })

  test('shows why the api refused the booking and keeps the dialog open', async () => {
    serve(3)
    server.use(
      http.post('/api/events/e1/book', () =>
        errorResponse(409, 'INSUFFICIENT_SEATS', 'Only 1 seat(s) left; cannot book 2.'),
      ),
    )
    const { user, dialog } = await openDialog()

    await user.click(within(dialog).getByRole('button', { name: /more tickets/i }))
    await user.click(within(dialog).getByRole('button', { name: /confirm booking/i }))

    expect(await within(dialog).findByRole('alert')).toHaveTextContent('Only 1 seat(s) left')
    expect(screen.getByRole('dialog')).toBeInTheDocument()
  })

  test('closes with escape without booking', async () => {
    serve(3)
    const { user } = await openDialog()

    await user.keyboard('{Escape}')

    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
  })
})
