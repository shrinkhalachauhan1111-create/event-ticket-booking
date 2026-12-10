import type { Event } from '../../api/types'

/** why an event cannot be booked right now, or null if it can. mirrors the api's rules for instant feedback. */
export type BookingBlock = 'sold-out' | 'started' | null

/** the ui offers at most this many tickets per booking; larger groups are rare and easy to split. */
export const MAX_TICKETS_PER_BOOKING = 20

export function bookingBlock(event: Event, now: Date): BookingBlock {
  // "started" is checked first: it is permanent, while seats can come back through cancellations
  if (new Date(event.starts_at).getTime() <= now.getTime()) return 'started'
  if (event.seats_available <= 0) return 'sold-out'
  return null
}

export function maxTickets(event: Event): number {
  return Math.min(event.seats_available, MAX_TICKETS_PER_BOOKING)
}

export function seatsLabel(seats: number): string {
  if (seats <= 0) return 'Sold out'
  if (seats < 20) return `${seats} seat${seats === 1 ? '' : 's'} left`
  return `${seats} seats available`
}
