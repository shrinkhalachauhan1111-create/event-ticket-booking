import { clsx } from 'clsx'
import { CalendarDays, MapPin } from 'lucide-react'
import { useId } from 'react'

import type { Event } from '../../api/types'
import { Button } from '../../components/ui/Button'
import { formatDateTime, formatDay, formatPrice } from '../../lib/format'
import { CATEGORY_STYLES } from './categoryStyles'
import { bookingBlock, seatsLabel } from './eventRules'

interface EventCardProps {
  event: Event
  now: Date
  onBook: (event: Event) => void
}

const BUTTON_TEXT = { 'sold-out': 'Sold out', started: 'Started' } as const

export function EventCard({ event, now, onBook }: EventCardProps) {
  const titleId = useId()
  const block = bookingBlock(event, now)
  const style = CATEGORY_STYLES[event.category]
  const { day, month } = formatDay(event.starts_at)
  const lowStock = event.seats_available > 0 && event.seats_available < 20

  return (
    <article
      aria-labelledby={titleId}
      className="group bg-surface border-line flex flex-col overflow-hidden rounded-3xl border shadow-sm transition hover:-translate-y-0.5 hover:shadow-lg"
    >
      <div className={clsx('relative h-28 bg-gradient-to-br p-4', style.gradient)}>
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_80%_20%,rgba(255,255,255,0.35),transparent_55%)]" />
        <div className="bg-surface/95 text-ink relative w-14 rounded-2xl py-1.5 text-center shadow-sm">
          <div className="text-xl leading-none font-extrabold">{day}</div>
          <div className="text-ink-muted mt-0.5 text-[10px] font-bold tracking-wider">{month}</div>
        </div>
        <span className="text-ink bg-surface/95 absolute top-4 right-4 rounded-full px-2.5 py-1 text-xs font-bold">
          {style.label}
        </span>
      </div>
      <div className="flex flex-1 flex-col p-5">
        <p className="text-ink-muted text-xs font-semibold tracking-wide">{event.code}</p>
        <h3 id={titleId} className="text-ink mt-1 text-lg leading-snug font-bold">
          {event.name}
        </h3>
        <ul className="text-ink-muted mt-3 space-y-1.5 text-sm">
          <li className="flex items-center gap-2">
            <MapPin aria-hidden="true" className="size-4 shrink-0" />
            <span>{event.venue}</span>
          </li>
          <li className="flex items-center gap-2">
            <CalendarDays aria-hidden="true" className="size-4 shrink-0" />
            <time dateTime={event.starts_at}>{formatDateTime(event.starts_at)}</time>
          </li>
        </ul>
        <div className="mt-auto flex items-end justify-between gap-3 pt-5">
          <div>
            <p className="text-ink text-xl font-extrabold">{formatPrice(event.price)}</p>
            <p
              className={clsx(
                'text-xs font-semibold',
                event.seats_available === 0
                  ? 'text-danger'
                  : lowStock
                    ? 'text-warning'
                    : 'text-success',
              )}
            >
              {seatsLabel(event.seats_available)}
            </p>
          </div>
          <Button
            onClick={() => onBook(event)}
            disabled={block !== null}
            variant={block ? 'secondary' : 'primary'}
          >
            {block ? BUTTON_TEXT[block] : 'Book'}
          </Button>
        </div>
      </div>
    </article>
  )
}
