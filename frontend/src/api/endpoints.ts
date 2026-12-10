import { apiFetch } from './client'
import type {
  Booking,
  Event,
  EventChanges,
  EventInput,
  EventPage,
  TokenResponse,
  User,
} from './types'

/** one function per api endpoint, so components never build urls by hand. */
export const api = {
  login: (email: string, password: string) =>
    apiFetch<TokenResponse>('/api/auth/login', { method: 'POST', body: { email, password } }),
  register: (body: { full_name: string; email: string; password: string }) =>
    apiFetch<User>('/api/auth/register', { method: 'POST', body }),
  me: () => apiFetch<User>('/api/auth/me'),

  searchEvents: (params: URLSearchParams) => apiFetch<EventPage>(`/api/events/search?${params}`),
  createEvent: (body: EventInput) => apiFetch<Event>('/api/events', { method: 'POST', body }),
  updateEvent: (id: string, body: EventChanges) =>
    apiFetch<Event>(`/api/events/${id}`, { method: 'PUT', body }),
  deleteEvent: (id: string) => apiFetch<void>(`/api/events/${id}`, { method: 'DELETE' }),
  addSeats: (id: string, seats: number) =>
    apiFetch<Event>(`/api/events/${id}/add-seats`, { method: 'POST', body: { seats } }),

  book: (eventId: string, tickets: number) =>
    apiFetch<Booking>(`/api/events/${eventId}/book`, { method: 'POST', body: { tickets } }),
  myBookings: () => apiFetch<Booking[]>('/api/bookings/me'),
  cancelBooking: (id: string) =>
    apiFetch<Booking>(`/api/bookings/${id}/cancel`, { method: 'POST' }),
}
