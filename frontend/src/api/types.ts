/** shapes returned by the booking api. money is a decimal string so it never picks up float error. */

export const CATEGORIES = ['concert', 'conference', 'sports', 'theatre', 'other'] as const
export type Category = (typeof CATEGORIES)[number]

export type Role = 'user' | 'admin'

export interface User {
  id: string
  email: string
  full_name: string
  role: Role
  created_at: string
}

export interface TokenResponse {
  access_token: string
  token_type: 'bearer'
  user: User
}

export interface Event {
  id: string
  code: string
  name: string
  venue: string
  category: Category
  starts_at: string
  price: string
  seats_available: number
}

export interface EventPage {
  items: Event[]
  total: number
  limit: number
  offset: number
}

export type EventInput = Omit<Event, 'id'>
export type EventChanges = Partial<Omit<EventInput, 'seats_available'>>

export interface EventSummary {
  id: string
  code: string
  name: string
  venue: string
  category: Category
  starts_at: string
}

export type BookingStatus = 'confirmed' | 'cancelled'

export interface Booking {
  id: string
  event: EventSummary
  tickets: number
  unit_price: string
  total_price: string
  status: BookingStatus
  booked_at: string
  cancelled_at: string | null
  can_cancel: boolean
}

export interface ApiErrorBody {
  error: { code: string; message: string; details: unknown }
}
