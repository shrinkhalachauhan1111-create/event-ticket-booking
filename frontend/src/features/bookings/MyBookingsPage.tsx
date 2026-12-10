import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { TicketX } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router'
import { toast } from 'sonner'

import { api } from '../../api/endpoints'
import type { Booking } from '../../api/types'
import { Alert } from '../../components/ui/Alert'
import { Button } from '../../components/ui/Button'
import { ConfirmDialog } from '../../components/ui/ConfirmDialog'
import { EmptyState } from '../../components/ui/EmptyState'
import { Skeleton } from '../../components/ui/Skeleton'
import { errorMessage } from '../../lib/errors'
import { formatDateTime } from '../../lib/format'
import { BookingCard } from './BookingCard'

export function MyBookingsPage() {
  const queryClient = useQueryClient()
  const [pendingCancel, setPendingCancel] = useState<Booking | null>(null)
  const bookings = useQuery({ queryKey: ['bookings', 'me'], queryFn: api.myBookings })

  const cancel = useMutation({
    mutationFn: (booking: Booking) => api.cancelBooking(booking.id),
    onSuccess: async () => {
      toast.success('Booking cancelled. Your seats are back on sale.')
      setPendingCancel(null)
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ['bookings'] }),
        queryClient.invalidateQueries({ queryKey: ['events'] }),
      ])
    },
  })

  const closeDialog = () => {
    setPendingCancel(null)
    cancel.reset()
  }

  return (
    <div className="flex flex-col gap-6">
      <header>
        <h1 className="text-ink text-3xl font-extrabold tracking-tight sm:text-4xl">My bookings</h1>
        <p className="text-ink-muted mt-1">Cancel any confirmed booking until its event begins.</p>
      </header>

      {bookings.isError ? (
        <div className="flex flex-col items-start gap-3">
          <Alert>Couldn't load your bookings. {bookings.error.message}</Alert>
          <Button variant="secondary" onClick={() => void bookings.refetch()}>
            Try again
          </Button>
        </div>
      ) : !bookings.data ? (
        <div className="flex flex-col gap-4" aria-busy="true" aria-label="Loading bookings">
          {Array.from({ length: 3 }, (_, i) => (
            <Skeleton key={i} className="h-28 rounded-3xl" />
          ))}
        </div>
      ) : bookings.data.length === 0 ? (
        <EmptyState icon={<TicketX aria-hidden="true" />} title="No bookings yet">
          <p>When you book tickets they'll show up here.</p>
          <Link
            to="/"
            className="bg-brand dark:text-canvas mt-4 inline-flex h-10 items-center rounded-xl px-4 text-sm font-semibold text-white"
          >
            Browse events
          </Link>
        </EmptyState>
      ) : (
        <div className="flex flex-col gap-4">
          {bookings.data.map((booking) => (
            <BookingCard key={booking.id} booking={booking} onCancel={setPendingCancel} />
          ))}
        </div>
      )}

      {pendingCancel && (
        <ConfirmDialog
          title="Cancel this booking?"
          confirmLabel="Yes, cancel"
          pending={cancel.isPending}
          error={errorMessage(cancel.error)}
          onConfirm={() => cancel.mutate(pendingCancel)}
          onClose={closeDialog}
        >
          Your {pendingCancel.tickets} ticket{pendingCancel.tickets === 1 ? '' : 's'} for{' '}
          <strong className="text-ink">{pendingCancel.event.name}</strong> on{' '}
          {formatDateTime(pendingCancel.event.starts_at)} will be released. This can't be undone.
        </ConfirmDialog>
      )}
    </div>
  )
}
