import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, test, vi } from 'vitest'

import type { Event } from '../../api/types'
import { makeEvent } from '../../test/fixtures'
import { EventCard } from './EventCard'

const NOW = new Date('2027-01-15T12:00:00Z')

describe('EventCard', () => {
  test('offers booking for an upcoming event with seats', async () => {
    const onBook = vi.fn<(event: Event) => void>()
    const event = makeEvent({ seats_available: 5 })
    render(<EventCard event={event} now={NOW} onBook={onBook} />)

    expect(screen.getByText('5 seats left')).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: /book/i }))

    expect(onBook).toHaveBeenCalledWith(event)
  })

  test('disables booking when the event is sold out', () => {
    render(
      <EventCard
        event={makeEvent({ seats_available: 0 })}
        now={NOW}
        onBook={vi.fn<(event: Event) => void>()}
      />,
    )

    expect(screen.getByRole('button', { name: /sold out/i })).toBeDisabled()
  })

  test('disables booking once the event has started', () => {
    render(
      <EventCard
        event={makeEvent({ starts_at: '2027-01-15T11:00:00Z' })}
        now={NOW}
        onBook={vi.fn<(event: Event) => void>()}
      />,
    )

    expect(screen.getByRole('button', { name: /started/i })).toBeDisabled()
  })
})
