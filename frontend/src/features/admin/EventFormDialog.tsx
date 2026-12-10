import { zodResolver } from '@hookform/resolvers/zod'
import { useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { toast } from 'sonner'

import { ApiError } from '../../api/client'
import { api } from '../../api/endpoints'
import { CATEGORIES, type Event } from '../../api/types'
import { Alert } from '../../components/ui/Alert'
import { Button } from '../../components/ui/Button'
import { Dialog } from '../../components/ui/Dialog'
import { SelectField } from '../../components/ui/SelectField'
import { TextField } from '../../components/ui/TextField'
import { toLocalInput } from '../../lib/datetime'
import { errorMessage } from '../../lib/errors'
import { CATEGORY_STYLES } from '../events/categoryStyles'
import {
  API_FIELD_TO_FORM,
  type EventFormValues,
  eventFormSchema,
  toEventChanges,
  toEventInput,
} from './eventSchema'

interface Props {
  /** the event being edited; omitted when creating a new one */
  event?: Event
  onClose: () => void
}

export function EventFormDialog({ event, onClose }: Props) {
  const editing = event !== undefined
  const queryClient = useQueryClient()
  const [serverError, setServerError] = useState<string | null>(null)
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<EventFormValues>({
    resolver: zodResolver(eventFormSchema),
    defaultValues: event
      ? {
          code: event.code,
          name: event.name,
          venue: event.venue,
          category: event.category,
          startsAt: toLocalInput(event.starts_at),
          price: event.price,
          seats: String(event.seats_available),
        }
      : { code: '', name: '', venue: '', category: 'concert', startsAt: '', price: '', seats: '' },
  })

  const onSubmit = handleSubmit(async (values) => {
    setServerError(null)
    try {
      const saved = editing
        ? await api.updateEvent(event.id, toEventChanges(values))
        : await api.createEvent(toEventInput(values))
      toast.success(editing ? `Saved ${saved.name}` : `Created ${saved.name}`)
      await queryClient.invalidateQueries({ queryKey: ['events'] })
      onClose()
    } catch (error) {
      if (error instanceof ApiError && error.code === 'EVENT_CODE_TAKEN') {
        setError('code', { message: error.message })
      } else if (error instanceof ApiError && error.code === 'VALIDATION_ERROR') {
        for (const [field, message] of Object.entries(error.fieldErrors())) {
          const formField = API_FIELD_TO_FORM[field]
          if (formField) setError(formField, { message })
        }
      } else {
        setServerError(errorMessage(error))
      }
    }
  })

  return (
    <Dialog title={editing ? 'Edit event' : 'New event'} onClose={onClose}>
      <form onSubmit={onSubmit} noValidate className="grid gap-4 sm:grid-cols-2">
        {serverError && <Alert className="sm:col-span-2">{serverError}</Alert>}
        <TextField
          label="Code"
          placeholder="ROCK-2027"
          error={errors.code?.message}
          {...register('code')}
          data-autofocus
        />
        <SelectField label="Category" error={errors.category?.message} {...register('category')}>
          {CATEGORIES.map((category) => (
            <option key={category} value={category}>
              {CATEGORY_STYLES[category].label}
            </option>
          ))}
        </SelectField>
        <TextField
          label="Name"
          className="sm:col-span-2"
          error={errors.name?.message}
          {...register('name')}
        />
        <TextField
          label="Venue"
          className="sm:col-span-2"
          error={errors.venue?.message}
          {...register('venue')}
        />
        <TextField
          label="Date and time"
          type="datetime-local"
          className="sm:col-span-2"
          hint="In your local time zone."
          error={errors.startsAt?.message}
          {...register('startsAt')}
        />
        <TextField
          label="Price (₹)"
          type="number"
          min={0}
          step="0.01"
          inputMode="decimal"
          error={errors.price?.message}
          {...register('price')}
        />
        {!editing && (
          <TextField
            label="Seats"
            type="number"
            min={0}
            step={1}
            inputMode="numeric"
            error={errors.seats?.message}
            {...register('seats')}
          />
        )}
        <div className="mt-2 flex flex-col-reverse gap-2 sm:col-span-2 sm:flex-row sm:justify-end">
          <Button variant="secondary" onClick={onClose}>
            Cancel
          </Button>
          <Button type="submit" loading={isSubmitting}>
            {editing ? 'Save changes' : 'Create event'}
          </Button>
        </div>
      </form>
    </Dialog>
  )
}
