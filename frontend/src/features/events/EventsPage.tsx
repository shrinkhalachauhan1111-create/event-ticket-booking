import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { SearchX } from 'lucide-react'
import { useMemo, useState } from 'react'

import { api } from '../../api/endpoints'
import type { Event } from '../../api/types'
import { Alert } from '../../components/ui/Alert'
import { Button } from '../../components/ui/Button'
import { EmptyState } from '../../components/ui/EmptyState'
import { Skeleton } from '../../components/ui/Skeleton'
import { useDebouncedValue } from '../../hooks/useDebouncedValue'
import { useNow } from '../../hooks/useNow'
import { BookDialog } from './BookDialog'
import { EventCard } from './EventCard'
import { EventFiltersPanel } from './EventFiltersPanel'
import { EMPTY_FILTERS, type EventFilters, buildSearchParams } from './searchParams'

const PAGE_SIZE = 12

export function EventsPage() {
  const now = useNow()
  const [filters, setFilters] = useState<EventFilters>(EMPTY_FILTERS)
  const [offset, setOffset] = useState(0)
  const [booking, setBooking] = useState<Event | null>(null)
  const debounced = useDebouncedValue(filters)

  const params = useMemo(() => buildSearchParams(debounced, offset, PAGE_SIZE), [debounced, offset])
  const query = useQuery({
    queryKey: ['events', 'search', params.toString()],
    queryFn: () => api.searchEvents(params),
    // keep showing the current page while the next one loads, so the grid does not flash
    placeholderData: keepPreviousData,
  })

  const changeFilters = (next: EventFilters) => {
    setFilters(next)
    setOffset(0)
  }

  const page = query.data
  const total = page?.total ?? 0

  return (
    <div className="flex flex-col gap-6">
      <header className="flex flex-wrap items-end justify-between gap-2">
        <div>
          <h1 className="text-ink text-3xl font-extrabold tracking-tight sm:text-4xl">
            Upcoming events
          </h1>
          <p className="text-ink-muted mt-1">Find something worth leaving the house for.</p>
        </div>
        {page && (
          <p className="text-ink-muted text-sm font-medium" aria-live="polite">
            {total} event{total === 1 ? '' : 's'}
          </p>
        )}
      </header>

      <EventFiltersPanel filters={filters} onChange={changeFilters} />

      {query.isError ? (
        <div className="flex flex-col items-start gap-3">
          <Alert>Couldn't load events. {query.error.message}</Alert>
          <Button variant="secondary" onClick={() => void query.refetch()}>
            Try again
          </Button>
        </div>
      ) : !page ? (
        <div
          className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3"
          aria-busy="true"
          aria-label="Loading events"
        >
          {Array.from({ length: 6 }, (_, i) => (
            <Skeleton key={i} className="h-80 rounded-3xl" />
          ))}
        </div>
      ) : page.items.length === 0 ? (
        <EmptyState icon={<SearchX aria-hidden="true" />} title="No events match your search">
          <p>Try a different name, widen the dates or price range, or clear the filters.</p>
          <Button variant="secondary" className="mt-4" onClick={() => changeFilters(EMPTY_FILTERS)}>
            Clear filters
          </Button>
        </EmptyState>
      ) : (
        <>
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {page.items.map((event) => (
              <EventCard key={event.id} event={event} now={now} onBook={setBooking} />
            ))}
          </div>
          {total > PAGE_SIZE && (
            <nav
              aria-label="Pagination"
              className="flex flex-wrap items-center justify-between gap-3"
            >
              <p className="text-ink-muted text-sm">
                Showing {offset + 1}–{Math.min(offset + PAGE_SIZE, total)} of {total}
              </p>
              <div className="flex gap-2">
                <Button
                  variant="secondary"
                  disabled={offset === 0}
                  onClick={() => setOffset(offset - PAGE_SIZE)}
                >
                  Previous
                </Button>
                <Button
                  variant="secondary"
                  disabled={offset + PAGE_SIZE >= total}
                  onClick={() => setOffset(offset + PAGE_SIZE)}
                >
                  Next
                </Button>
              </div>
            </nav>
          )}
        </>
      )}

      {booking && <BookDialog event={booking} onClose={() => setBooking(null)} />}
    </div>
  )
}
