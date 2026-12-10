import { clsx } from 'clsx'
import { CalendarDays, MapPin, Ticket } from 'lucide-react'
import { useId } from 'react'

import type { Booking } from '../../api/types'
import { Button } from '../../components/ui/Button'
import { formatDateTime, formatPrice } from '../../lib/format'
import { CATEGORY_STYLES } from '../events/categoryStyles'

export function BookingCard({
  booking,
  onCancel,
}: {
  booking: Booking
  onCancel: (booking: Booking) => void
}) {
  const titleId = useId()
  const { event } = booking
  const cancelled = booking.status === 'cancelled'

  return (
    <article
      aria-labelledby={titleId}
      className={clsx(
        'bg-surface border-line flex flex-col gap-4 rounded-3xl border p-5 shadow-sm sm:flex-row sm:items-center',
        cancelled && 'opacity-75',
      )}
    >
      <div
        className={clsx(
          'grid size-14 shrink-0 place-items-center rounded-2xl bg-gradient-to-br text-white',
          CATEGORY_STYLES[event.category].gradient,
        )}
      >
        <Ticket aria-hidden="true" className="size-6" />
      </div>
      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-center gap-2">
          <h2
            id={titleId}
            className={clsx('text-ink text-lg font-bold', cancelled && 'line-through decoration-2')}
          >
            {event.name}
          </h2>
          <span
            className={clsx(
              'rounded-full px-2.5 py-0.5 text-xs font-bold',
              cancelled ? 'bg-surface-muted text-ink-muted' : 'bg-success-soft text-success',
            )}
          >
            {cancelled ? 'Cancelled' : 'Confirmed'}
          </span>
        </div>
        <ul className="text-ink-muted mt-2 flex flex-wrap gap-x-4 gap-y-1 text-sm">
          <li className="flex items-center gap-1.5">
            <CalendarDays aria-hidden="true" className="size-4" />
            <time dateTime={event.starts_at}>{formatDateTime(event.starts_at)}</time>
          </li>
          <li className="flex items-center gap-1.5">
            <MapPin aria-hidden="true" className="size-4" />
            {event.venue}
          </li>
        </ul>
        <p className="text-ink-muted mt-1 text-xs">
          Booked {formatDateTime(booking.booked_at)}
          {booking.cancelled_at && ` · cancelled ${formatDateTime(booking.cancelled_at)}`}
        </p>
      </div>
      <div className="flex items-center justify-between gap-4 sm:flex-col sm:items-end">
        <div className="sm:text-right">
          <p className="text-ink text-xl font-extrabold">{formatPrice(booking.total_price)}</p>
          <p className="text-ink-muted text-xs">
            {booking.tickets} ticket{booking.tickets === 1 ? '' : 's'} ×{' '}
            {formatPrice(booking.unit_price)}
          </p>
        </div>
        {booking.can_cancel && (
          <Button variant="secondary" size="sm" onClick={() => onCancel(booking)}>
            Cancel booking
          </Button>
        )}
      </div>
    </article>
  )
}
