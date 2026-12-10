import { zodResolver } from '@hookform/resolvers/zod'
import { useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { toast } from 'sonner'
import { z } from 'zod'

import { api } from '../../api/endpoints'
import type { Event } from '../../api/types'
import { Alert } from '../../components/ui/Alert'
import { Button } from '../../components/ui/Button'
import { Dialog } from '../../components/ui/Dialog'
import { TextField } from '../../components/ui/TextField'
import { errorMessage } from '../../lib/errors'

const schema = z.object({
  seats: z.string().refine((v) => /^\d+$/.test(v) && Number(v) >= 1, {
    error: 'Enter a whole number, at least 1.',
  }),
})

export function AddSeatsDialog({ event, onClose }: { event: Event; onClose: () => void }) {
  const queryClient = useQueryClient()
  const [serverError, setServerError] = useState<string | null>(null)
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm({ resolver: zodResolver(schema), defaultValues: { seats: '' } })

  const onSubmit = handleSubmit(async ({ seats }) => {
    setServerError(null)
    try {
      const updated = await api.addSeats(event.id, Number(seats))
      toast.success(
        `Added ${seats} seats to ${event.name}. ${updated.seats_available} now available.`,
      )
      await queryClient.invalidateQueries({ queryKey: ['events'] })
      onClose()
    } catch (error) {
      setServerError(errorMessage(error))
    }
  })

  return (
    <Dialog
      title="Add seats"
      description={
        <>
          {event.name} currently has {event.seats_available} seat
          {event.seats_available === 1 ? '' : 's'} available.
        </>
      }
      onClose={onClose}
    >
      <form onSubmit={onSubmit} noValidate className="flex flex-col gap-4">
        {serverError && <Alert>{serverError}</Alert>}
        <TextField
          label="Seats to add"
          type="number"
          min={1}
          step={1}
          inputMode="numeric"
          error={errors.seats?.message}
          data-autofocus
          {...register('seats')}
        />
        <div className="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <Button variant="secondary" onClick={onClose}>
            Cancel
          </Button>
          <Button type="submit" loading={isSubmitting}>
            Add seats
          </Button>
        </div>
      </form>
    </Dialog>
  )
}
