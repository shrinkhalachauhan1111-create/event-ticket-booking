import { z } from 'zod'

/** client-side rules mirror the api's, so most mistakes are caught before a round trip. */

export const loginSchema = z.object({
  email: z.email({ error: 'Enter a valid email address.' }),
  password: z.string().min(1, { error: 'Enter your password.' }),
})
export type LoginValues = z.infer<typeof loginSchema>

export const registerSchema = z.object({
  full_name: z.string().trim().min(1, { error: 'Enter your name.' }).max(100),
  email: z.email({ error: 'Enter a valid email address.' }),
  password: z
    .string()
    .min(8, { error: 'Use at least 8 characters.' })
    .max(72, { error: 'Use at most 72 characters.' })
    .refine((value) => /[a-z]/i.test(value) && /\d/.test(value), {
      error: 'Include at least one letter and one digit.',
    }),
})
export type RegisterValues = z.infer<typeof registerSchema>
