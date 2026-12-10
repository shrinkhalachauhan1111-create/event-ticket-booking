import type { Booking, Event, User } from '../api/types'

/** test data builders: sensible defaults, override only what a test cares about. */

export function makeEvent(overrides: Partial<Event> = {}): Event {
  return {
    id: 'evt-1',
    code: 'ROCK-2027',
    name: 'Rock Night',
    venue: 'Arena One',
    category: 'concert',
    starts_at: '2027-02-14T14:30:00Z',
    price: '1499.00',
    seats_available: 100,
    ...overrides,
  }
}

export function makeUser(overrides: Partial<User> = {}): User {
  return {
    id: 'usr-1',
    email: 'asha@example.com',
    full_name: 'Asha Rao',
    role: 'user',
    created_at: '2027-01-01T00:00:00Z',
    ...overrides,
  }
}

export function makeBooking(overrides: Partial<Booking> = {}): Booking {
  const event = makeEvent()
  return {
    id: 'bkg-1',
    event: {
      id: event.id,
      code: event.code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      starts_at: event.starts_at,
    },
    tickets: 2,
    unit_price: '1499.00',
    total_price: '2998.00',
    status: 'confirmed',
    booked_at: '2027-01-10T10:00:00Z',
    cancelled_at: null,
    can_cancel: true,
    ...overrides,
  }
}
