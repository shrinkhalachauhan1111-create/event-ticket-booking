import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Minus, Plus } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'

import { ApiError } from '../../api/client'
import { api } from '../../api/endpoints'
import type { Event } from '../../api/types'
import { Alert } from '../../components/ui/Alert'
import { Button } from '../../components/ui/Button'
import { Dialog } from '../../components/ui/Dialog'
import { formatDateTime, formatPrice } from '../../lib/format'
import { multiplyPrice } from '../../lib/money'
import { maxTickets } from './eventRules'

export function BookDialog({ event, onClose }: { event: Event; onClose: () => void }) {
  const queryClient = useQueryClient()
  const [tickets, setTickets] = useState(1)
  const max = maxTickets(event)

  const booking = useMutation({
    mutationFn: () => api.book(event.id, tickets),
    onSuccess: async (result) => {
      toast.success(
        `Booked ${result.tickets} ticket${result.tickets === 1 ? '' : 's'} for ${event.name}`,
      )
      onClose()
      // seat counts changed, and the new booking belongs in "my bookings"
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ['events'] }),
        queryClient.invalidateQueries({ queryKey: ['bookings'] }),
      ])
    },
  })

  const error =
    booking.error instanceof ApiError
      ? booking.error.message
      : booking.error
        ? 'Booking failed.'
        : null

  return (
    <Dialog
      title={event.name}
      description={
        <>
          {event.venue} · {formatDateTime(event.starts_at)}
        </>
      }
      onClose={onClose}
    >
      <div className="bg-surface-muted flex items-center justify-between rounded-2xl p-4">
        <div>
          <p className="text-ink text-sm font-semibold">Tickets</p>
          <p className="text-ink-muted text-xs">
            {formatPrice(event.price)} each · up to {max}
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Button
            variant="secondary"
            size="sm"
            className="size-9 px-0"
            aria-label="Fewer tickets"
            disabled={tickets <= 1}
            onClick={() => setTickets((n) => n - 1)}
          >
            <Minus aria-hidden="true" className="size-4" />
          </Button>
          <span aria-live="polite" className="text-ink w-6 text-center text-lg font-extrabold">
            {tickets}
          </span>
          <Button
            variant="secondary"
            size="sm"
            className="size-9 px-0"
            aria-label="More tickets"
            disabled={tickets >= max}
            onClick={() => setTickets((n) => n + 1)}
          >
            <Plus aria-hidden="true" className="size-4" />
          </Button>
        </div>
      </div>

      <div className="mt-4 flex items-center justify-between px-1">
        <span className="text-ink-muted text-sm font-medium">Total</span>
        <span className="text-ink text-2xl font-extrabold">
          {formatPrice(multiplyPrice(event.price, tickets))}
        </span>
      </div>

      {error && <Alert className="mt-4">{error}</Alert>}

      <div className="mt-6 flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
        <Button variant="secondary" onClick={onClose}>
          Cancel
        </Button>
        <Button data-autofocus loading={booking.isPending} onClick={() => booking.mutate()}>
          Confirm booking
        </Button>
      </div>
    </Dialog>
  )
}
