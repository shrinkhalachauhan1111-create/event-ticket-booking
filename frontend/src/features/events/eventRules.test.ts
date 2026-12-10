import { describe, expect, test } from 'vitest'

import { makeEvent } from '../../test/fixtures'
import { bookingBlock, maxTickets, seatsLabel } from './eventRules'

const NOW = new Date('2027-01-15T12:00:00Z')

describe('bookingBlock', () => {
  test('a future event with seats can be booked', () => {
    expect(bookingBlock(makeEvent({ seats_available: 3 }), NOW)).toBeNull()
  })

  test('a sold-out event cannot be booked', () => {
    expect(bookingBlock(makeEvent({ seats_available: 0 }), NOW)).toBe('sold-out')
  })

  test('an event that has started cannot be booked, even with seats left', () => {
    expect(bookingBlock(makeEvent({ starts_at: '2027-01-15T12:00:00Z' }), NOW)).toBe('started')
    expect(bookingBlock(makeEvent({ starts_at: '2027-01-15T11:00:00Z' }), NOW)).toBe('started')
  })

  test('started wins over sold out, because it can never change', () => {
    expect(
      bookingBlock(makeEvent({ starts_at: '2027-01-01T00:00:00Z', seats_available: 0 }), NOW),
    ).toBe('started')
  })
})

describe('maxTickets', () => {
  test('is the seats left, so a booking can never ask for more than exist', () => {
    expect(maxTickets(makeEvent({ seats_available: 4 }))).toBe(4)
  })

  test('is capped per booking for very large events', () => {
    expect(maxTickets(makeEvent({ seats_available: 5000 }))).toBe(20)
  })
})

describe('seatsLabel', () => {
  test.each([
    [0, 'Sold out'],
    [1, '1 seat left'],
    [7, '7 seats left'],
    [250, '250 seats available'],
  ])('%i seats -> %s', (seats, label) => {
    expect(seatsLabel(seats)).toBe(label)
  })
})
