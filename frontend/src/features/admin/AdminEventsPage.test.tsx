import { screen, waitFor, within } from '@testing-library/react'
import { http, HttpResponse } from 'msw'
import { describe, expect, test } from 'vitest'

import type { Event } from '../../api/types'
import { makeEvent, makeUser } from '../../test/fixtures'
import { errorResponse, renderApp } from '../../test/render'
import { server } from '../../test/server'

const ADMIN = makeUser({ role: 'admin', full_name: 'Site Admin' })
const ROCK = makeEvent({ id: 'e1', code: 'ROCK-2027', name: 'Rock Night', seats_available: 40 })

function serveEvents(events: Event[]) {
  server.use(
    http.get('/api/events/search', () =>
      HttpResponse.json({ items: events, total: events.length, limit: 100, offset: 0 }),
    ),
  )
}

async function openAdmin() {
  const view = renderApp('/admin', { as: ADMIN })
  await screen.findByRole('heading', { name: /manage events/i })
  return view
}

describe('AdminEventsPage', () => {
  test('lists events with their code, seats and actions', async () => {
    serveEvents([ROCK])
    await openAdmin()

    const row = await screen.findByRole('row', { name: /rock night/i })
    expect(within(row).getByText('ROCK-2027')).toBeInTheDocument()
    expect(within(row).getByText('40')).toBeInTheDocument()
    expect(within(row).getByRole('button', { name: /edit rock night/i })).toBeInTheDocument()
    expect(
      within(row).getByRole('button', { name: /add seats to rock night/i }),
    ).toBeInTheDocument()
    expect(within(row).getByRole('button', { name: /delete rock night/i })).toBeInTheDocument()
  })

  test('creates an event from the form', async () => {
    serveEvents([])
    let body: unknown
    server.use(
      http.post('/api/events', async ({ request }) => {
        body = await request.json()
        serveEvents([ROCK])
        return HttpResponse.json(ROCK, { status: 201 })
      }),
    )
    const { user } = await openAdmin()

    await user.click(screen.getByRole('button', { name: /new event/i }))
    const dialog = await screen.findByRole('dialog', { name: /new event/i })
    await user.type(within(dialog).getByLabelText(/code/i), 'rock-2027')
    await user.type(within(dialog).getByLabelText(/^name/i), 'Rock Night')
    await user.type(within(dialog).getByLabelText(/venue/i), 'Arena One')
    await user.selectOptions(within(dialog).getByLabelText(/category/i), 'concert')
    await user.type(within(dialog).getByLabelText(/date and time/i), '2027-02-14T20:00')
    await user.type(within(dialog).getByLabelText(/price/i), '1499')
    await user.type(within(dialog).getByLabelText(/seats/i), '40')
    await user.click(within(dialog).getByRole('button', { name: /create event/i }))

    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    expect(body).toEqual({
      code: 'ROCK-2027',
      name: 'Rock Night',
      venue: 'Arena One',
      category: 'concert',
      starts_at: new Date('2027-02-14T20:00').toISOString(),
      price: '1499.00',
      seats_available: 40,
    })
    expect(await screen.findByRole('row', { name: /rock night/i })).toBeInTheDocument()
  })

  test('validates the form before submitting', async () => {
    serveEvents([])
    const { user } = await openAdmin()

    await user.click(screen.getByRole('button', { name: /new event/i }))
    const dialog = await screen.findByRole('dialog')
    await user.type(within(dialog).getByLabelText(/code/i), 'bad code!')
    await user.type(within(dialog).getByLabelText(/price/i), '-5')
    await user.click(within(dialog).getByRole('button', { name: /create event/i }))

    expect(await within(dialog).findByText(/letters, digits, - and _/i)).toBeInTheDocument()
    expect(within(dialog).getByText(/enter a name/i)).toBeInTheDocument()
    expect(within(dialog).getByText(/price can't be negative/i)).toBeInTheDocument()
  })

  test('shows a duplicate code next to the code field', async () => {
    serveEvents([])
    server.use(
      http.post('/api/events', () =>
        errorResponse(409, 'EVENT_CODE_TAKEN', 'An event with code ROCK-2027 already exists.'),
      ),
    )
    const { user } = await openAdmin()

    await user.click(screen.getByRole('button', { name: /new event/i }))
    const dialog = await screen.findByRole('dialog')
    await user.type(within(dialog).getByLabelText(/code/i), 'ROCK-2027')
    await user.type(within(dialog).getByLabelText(/^name/i), 'Rock Night')
    await user.type(within(dialog).getByLabelText(/venue/i), 'Arena One')
    await user.type(within(dialog).getByLabelText(/date and time/i), '2027-02-14T20:00')
    await user.type(within(dialog).getByLabelText(/price/i), '10')
    await user.type(within(dialog).getByLabelText(/seats/i), '5')
    await user.click(within(dialog).getByRole('button', { name: /create event/i }))

    expect(
      await within(dialog).findByText('An event with code ROCK-2027 already exists.'),
    ).toBeInTheDocument()
    expect(within(dialog).getByLabelText(/code/i)).toHaveAttribute('aria-invalid', 'true')
  })

  test('edits an event without touching its seats', async () => {
    serveEvents([ROCK])
    let body: Record<string, unknown> | undefined
    server.use(
      http.put('/api/events/e1', async ({ request }) => {
        body = (await request.json()) as Record<string, unknown>
        return HttpResponse.json({ ...ROCK, name: 'Rock Night II' })
      }),
    )
    const { user } = await openAdmin()

    await user.click(await screen.findByRole('button', { name: /edit rock night/i }))
    const dialog = await screen.findByRole('dialog', { name: /edit event/i })
    expect(within(dialog).getByLabelText(/code/i)).toHaveValue('ROCK-2027')
    expect(within(dialog).queryByLabelText(/seats/i)).not.toBeInTheDocument()
    const name = within(dialog).getByLabelText(/^name/i)
    await user.clear(name)
    await user.type(name, 'Rock Night II')
    await user.click(within(dialog).getByRole('button', { name: /save changes/i }))

    await waitFor(() => expect(body?.name).toBe('Rock Night II'))
    expect(body).not.toHaveProperty('seats_available')
  })

  test('adds seats to an event', async () => {
    serveEvents([ROCK])
    let body: unknown
    server.use(
      http.post('/api/events/e1/add-seats', async ({ request }) => {
        body = await request.json()
        return HttpResponse.json({ ...ROCK, seats_available: 90 })
      }),
    )
    const { user } = await openAdmin()

    await user.click(await screen.findByRole('button', { name: /add seats to rock night/i }))
    const dialog = await screen.findByRole('dialog', { name: /add seats/i })
    await user.type(within(dialog).getByLabelText(/seats to add/i), '50')
    await user.click(within(dialog).getByRole('button', { name: /^add seats$/i }))

    expect(body).toEqual({ seats: 50 })
    expect(await screen.findByText(/added 50 seats/i)).toBeInTheDocument()
  })

  test('rejects a seat count below one', async () => {
    serveEvents([ROCK])
    const { user } = await openAdmin()

    await user.click(await screen.findByRole('button', { name: /add seats to rock night/i }))
    const dialog = await screen.findByRole('dialog')
    await user.type(within(dialog).getByLabelText(/seats to add/i), '0')
    await user.click(within(dialog).getByRole('button', { name: /^add seats$/i }))

    expect(await within(dialog).findByText(/at least 1/i)).toBeInTheDocument()
  })

  test('deletes an event after confirmation, and explains when it cannot', async () => {
    serveEvents([ROCK])
    server.use(
      http.delete('/api/events/e1', () =>
        errorResponse(
          409,
          'EVENT_HAS_BOOKINGS',
          'This event has confirmed bookings; cancel them before deleting the event.',
        ),
      ),
    )
    const { user } = await openAdmin()

    await user.click(await screen.findByRole('button', { name: /delete rock night/i }))
    const dialog = await screen.findByRole('dialog', { name: /delete rock night/i })
    await user.click(within(dialog).getByRole('button', { name: /yes, delete/i }))

    expect(await within(dialog).findByRole('alert')).toHaveTextContent(/confirmed bookings/i)
  })
})
