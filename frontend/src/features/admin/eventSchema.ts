import { z } from 'zod'

import { CATEGORIES, type EventChanges, type EventInput } from '../../api/types'
import { fromLocalInput } from '../../lib/datetime'

/** the event form, as strings straight from the inputs; mirrors the api's validation. */
export const eventFormSchema = z.object({
  code: z
    .string()
    .trim()
    .regex(/^[A-Za-z0-9][A-Za-z0-9_-]{1,31}$/, { error: 'Use 2–32 letters, digits, - and _.' }),
  name: z.string().trim().min(1, { error: 'Enter a name.' }).max(120),
  venue: z.string().trim().min(1, { error: 'Enter a venue.' }).max(120),
  category: z.enum(CATEGORIES),
  startsAt: z.string().min(1, { error: 'Pick a date and time.' }),
  price: z
    .string()
    .min(1, { error: 'Enter a price (0 for free).' })
    .refine((v) => Number(v) >= 0, { error: "Price can't be negative." })
    .refine((v) => /^\d+(\.\d{1,2})?$/.test(v), { error: 'Use at most two decimal places.' }),
  // only used when creating; seats change through bookings and "add seats" afterwards
  seats: z.string().refine((v) => /^\d+$/.test(v), { error: 'Enter a whole number of seats.' }),
})

export type EventFormValues = z.infer<typeof eventFormSchema>

export function toEventInput(values: EventFormValues): EventInput {
  return { ...toEventChanges(values), seats_available: Number(values.seats) }
}

export function toEventChanges(values: EventFormValues): Required<EventChanges> {
  return {
    code: values.code.trim().toUpperCase(),
    name: values.name.trim(),
    venue: values.venue.trim(),
    category: values.category,
    starts_at: fromLocalInput(values.startsAt),
    price: Number(values.price).toFixed(2),
  }
}

/** api field names -> form field names, for showing server validation errors on the right input. */
export const API_FIELD_TO_FORM: Record<string, keyof EventFormValues> = {
  code: 'code',
  name: 'name',
  venue: 'venue',
  category: 'category',
  starts_at: 'startsAt',
  price: 'price',
  seats_available: 'seats',
}
