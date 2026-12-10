import { ApiError } from '../api/client'

/** a user-facing message for any failure, preferring the api's own explanation. */
export function errorMessage(
  error: unknown,
  fallback = 'Something went wrong. Please try again.',
): string | null {
  if (!error) return null
  return error instanceof ApiError ? error.message : fallback
}
