import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { CalendarPlus, Pencil, Plus, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'

import { api } from '../../api/endpoints'
import type { Event } from '../../api/types'
import { Alert } from '../../components/ui/Alert'
import { Button } from '../../components/ui/Button'
import { ConfirmDialog } from '../../components/ui/ConfirmDialog'
import { EmptyState } from '../../components/ui/EmptyState'
import { Skeleton } from '../../components/ui/Skeleton'
import { errorMessage } from '../../lib/errors'
import { formatDateTime, formatPrice } from '../../lib/format'
import { CATEGORY_STYLES } from '../events/categoryStyles'
import { AddSeatsDialog } from './AddSeatsDialog'
import { EventFormDialog } from './EventFormDialog'

type Action = { kind: 'create' } | { kind: 'edit' | 'seats' | 'delete'; event: Event } | null

const ADMIN_PARAMS = new URLSearchParams({ limit: '100', offset: '0' })

export function AdminEventsPage() {
  const queryClient = useQueryClient()
  const [action, setAction] = useState<Action>(null)
  const events = useQuery({
    queryKey: ['events', 'admin'],
    queryFn: () => api.searchEvents(ADMIN_PARAMS),
  })

  const remove = useMutation({
    mutationFn: (event: Event) => api.deleteEvent(event.id),
    onSuccess: async (_, event) => {
      toast.success(`Deleted ${event.name}`)
      setAction(null)
      await queryClient.invalidateQueries({ queryKey: ['events'] })
    },
  })

  const close = () => {
    setAction(null)
    remove.reset()
  }

  return (
    <div className="flex flex-col gap-6">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-ink text-3xl font-extrabold tracking-tight sm:text-4xl">
            Manage events
          </h1>
          <p className="text-ink-muted mt-1">
            Create, update and remove upcoming events, and add seats.
          </p>
        </div>
        <Button onClick={() => setAction({ kind: 'create' })}>
          <Plus aria-hidden="true" className="size-4" />
          New event
        </Button>
      </header>

      {events.isError ? (
        <Alert>Couldn't load events. {events.error.message}</Alert>
      ) : !events.data ? (
        <Skeleton className="h-64 rounded-3xl" />
      ) : events.data.items.length === 0 ? (
        <EmptyState icon={<CalendarPlus aria-hidden="true" />} title="No upcoming events">
          Create the first one with "New event".
        </EmptyState>
      ) : (
        <div className="bg-surface border-line overflow-x-auto rounded-3xl border shadow-sm">
          <table className="w-full min-w-[760px] text-left text-sm">
            <thead className="text-ink-muted border-line border-b text-xs tracking-wide uppercase">
              <tr>
                <th scope="col" className="px-5 py-3 font-semibold">
                  Event
                </th>
                <th scope="col" className="px-5 py-3 font-semibold">
                  Starts
                </th>
                <th scope="col" className="px-5 py-3 text-right font-semibold">
                  Price
                </th>
                <th scope="col" className="px-5 py-3 text-right font-semibold">
                  Seats
                </th>
                <th scope="col" className="px-5 py-3 text-right font-semibold">
                  <span className="sr-only">Actions</span>
                </th>
              </tr>
            </thead>
            <tbody className="divide-line divide-y">
              {events.data.items.map((event) => (
                <tr key={event.id} className="hover:bg-surface-muted/60">
                  <td className="px-5 py-3.5">
                    <p className="text-ink font-semibold">{event.name}</p>
                    <p className="text-ink-muted text-xs">
                      <span className="font-mono">{event.code}</span> ·{' '}
                      {CATEGORY_STYLES[event.category].label} · {event.venue}
                    </p>
                  </td>
                  <td className="text-ink-muted px-5 py-3.5 whitespace-nowrap">
                    {formatDateTime(event.starts_at)}
                  </td>
                  <td className="text-ink px-5 py-3.5 text-right font-semibold">
                    {formatPrice(event.price)}
                  </td>
                  <td className="text-ink px-5 py-3.5 text-right font-semibold tabular-nums">
                    {event.seats_available}
                  </td>
                  <td className="px-5 py-3.5" aria-label={`Actions for ${event.name}`}>
                    <div className="flex justify-end gap-1">
                      <IconButton
                        label={`Edit ${event.name}`}
                        onClick={() => setAction({ kind: 'edit', event })}
                      >
                        <Pencil aria-hidden="true" className="size-4" />
                      </IconButton>
                      <IconButton
                        label={`Add seats to ${event.name}`}
                        onClick={() => setAction({ kind: 'seats', event })}
                      >
                        <Plus aria-hidden="true" className="size-4" />
                      </IconButton>
                      <IconButton
                        label={`Delete ${event.name}`}
                        danger
                        onClick={() => setAction({ kind: 'delete', event })}
                      >
                        <Trash2 aria-hidden="true" className="size-4" />
                      </IconButton>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {action?.kind === 'create' && <EventFormDialog onClose={close} />}
      {action?.kind === 'edit' && <EventFormDialog event={action.event} onClose={close} />}
      {action?.kind === 'seats' && <AddSeatsDialog event={action.event} onClose={close} />}
      {action?.kind === 'delete' && (
        <ConfirmDialog
          title={`Delete ${action.event.name}?`}
          confirmLabel="Yes, delete"
          pending={remove.isPending}
          error={errorMessage(remove.error)}
          onConfirm={() => remove.mutate(action.event)}
          onClose={close}
        >
          The event will be removed permanently. Events with confirmed bookings can't be deleted.
        </ConfirmDialog>
      )}
    </div>
  )
}

function IconButton({
  label,
  danger = false,
  onClick,
  children,
}: {
  label: string
  danger?: boolean
  onClick: () => void
  children: React.ReactNode
}) {
  return (
    <button
      type="button"
      aria-label={label}
      title={label}
      onClick={onClick}
      className={
        danger
          ? 'text-ink-muted hover:bg-danger-soft hover:text-danger grid size-9 place-items-center rounded-lg'
          : 'text-ink-muted hover:bg-brand-soft hover:text-brand grid size-9 place-items-center rounded-lg'
      }
    >
      {children}
    </button>
  )
}
