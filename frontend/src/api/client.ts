import type { ApiErrorBody } from './types'

/** where the session token lives between page loads. */
export const TOKEN_KEY = 'ticketly.token'

// empty in development: vite proxies /api to the backend. set VITE_API_URL when the api is on another origin
const BASE_URL = (import.meta.env.VITE_API_URL as string | undefined)?.replace(/\/$/, '') ?? ''

/** a failed api call, carrying the api's error code so callers can react to specific failures. */
export class ApiError extends Error {
  readonly status: number
  readonly code: string
  readonly details: unknown

  constructor(status: number, code: string, message: string, details: unknown = null) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.details = details
  }

  /** validation details as { field: message }, for showing errors next to form inputs. */
  fieldErrors(): Record<string, string> {
    if (!Array.isArray(this.details)) return {}
    const entries = this.details.flatMap((item: unknown) =>
      isFieldError(item) ? [[item.field, item.message] as const] : [],
    )
    return Object.fromEntries(entries)
  }
}

function isFieldError(item: unknown): item is { field: string; message: string } {
  return typeof item === 'object' && item !== null && 'field' in item && 'message' in item
}

// storage can throw (private mode, blocked cookies); a missing token simply means "logged out"
export const tokenStore = {
  get(): string | null {
    try {
      return localStorage.getItem(TOKEN_KEY)
    } catch {
      return null
    }
  },
  set(token: string): void {
    try {
      localStorage.setItem(TOKEN_KEY, token)
    } catch {
      /* the session then lasts until reload, which is acceptable */
    }
  },
  clear(): void {
    try {
      localStorage.removeItem(TOKEN_KEY)
    } catch {
      /* nothing to clear */
    }
  },
}

let onUnauthorized: (() => void) | null = null

/** called when an authenticated request comes back 401, i.e. the session expired. */
export function setUnauthorizedHandler(handler: (() => void) | null): void {
  onUnauthorized = handler
}

interface RequestOptions {
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE'
  body?: unknown
  signal?: AbortSignal
}

export async function apiFetch<T = unknown>(
  path: string,
  options: RequestOptions = {},
): Promise<T> {
  const token = tokenStore.get()
  const headers: Record<string, string> = { Accept: 'application/json' }
  if (options.body !== undefined) headers['Content-Type'] = 'application/json'
  if (token) headers.Authorization = `Bearer ${token}`

  let response: Response
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      method: options.method ?? 'GET',
      headers,
      body: options.body === undefined ? undefined : JSON.stringify(options.body),
      signal: options.signal,
    })
  } catch {
    throw new ApiError(
      0,
      'NETWORK_ERROR',
      'Could not reach the server. Check your connection and try again.',
    )
  }

  if (response.status === 204) return undefined as T
  const payload: unknown = await response.json().catch(() => null)

  if (!response.ok) {
    if (response.status === 401 && token) onUnauthorized?.()
    throw toApiError(response, payload)
  }
  return payload as T
}

function toApiError(response: Response, payload: unknown): ApiError {
  if (isErrorBody(payload)) {
    const { code, message, details } = payload.error
    return new ApiError(response.status, code, message, details)
  }
  return new ApiError(response.status, 'HTTP_ERROR', `Request failed (${response.status}).`)
}

function isErrorBody(payload: unknown): payload is ApiErrorBody {
  return typeof payload === 'object' && payload !== null && 'error' in payload
}
