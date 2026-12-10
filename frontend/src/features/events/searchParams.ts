import type { Category } from '../../api/types'

/** the search form's state. strings mirror the inputs; empty string means "not filtering on this". */
export interface EventFilters {
  q: string
  venue: string
  category: Category | ''
  dateFrom: string
  dateTo: string
  priceMin: string
  priceMax: string
}

export const EMPTY_FILTERS: EventFilters = {
  q: '',
  venue: '',
  category: '',
  dateFrom: '',
  dateTo: '',
  priceMin: '',
  priceMax: '',
}

const API_NAMES: Record<keyof EventFilters, string> = {
  q: 'q',
  venue: 'venue',
  category: 'category',
  dateFrom: 'date_from',
  dateTo: 'date_to',
  priceMin: 'price_min',
  priceMax: 'price_max',
}

export function buildSearchParams(
  filters: EventFilters,
  offset: number,
  limit: number,
): URLSearchParams {
  const params = new URLSearchParams()
  for (const key of Object.keys(API_NAMES) as (keyof EventFilters)[]) {
    const value = filters[key].trim()
    if (value) params.set(API_NAMES[key], value)
  }
  params.set('limit', String(limit))
  params.set('offset', String(offset))
  return params
}

/** how many panel filters are set; the search box is visible on its own so it is not counted. */
export function activeFilterCount(filters: EventFilters): number {
  return (Object.keys(filters) as (keyof EventFilters)[]).filter(
    (key) => key !== 'q' && filters[key].trim() !== '',
  ).length
}
