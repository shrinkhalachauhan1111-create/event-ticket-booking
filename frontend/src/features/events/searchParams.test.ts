import { describe, expect, test } from 'vitest'

import { EMPTY_FILTERS, activeFilterCount, buildSearchParams } from './searchParams'

describe('buildSearchParams', () => {
  test('omits empty and whitespace-only filters', () => {
    const params = buildSearchParams({ ...EMPTY_FILTERS, q: '  ', venue: '' }, 0, 12)

    expect(params.toString()).toBe('limit=12&offset=0')
  })

  test('includes every filled filter, trimmed', () => {
    const params = buildSearchParams(
      {
        q: ' jazz ',
        venue: 'Mumbai',
        category: 'concert',
        dateFrom: '2027-02-01',
        dateTo: '2027-02-28',
        priceMin: '100',
        priceMax: '2500',
      },
      24,
      12,
    )

    expect(Object.fromEntries(params)).toEqual({
      q: 'jazz',
      venue: 'Mumbai',
      category: 'concert',
      date_from: '2027-02-01',
      date_to: '2027-02-28',
      price_min: '100',
      price_max: '2500',
      limit: '12',
      offset: '24',
    })
  })
})

test('activeFilterCount ignores the free-text query and empty fields', () => {
  expect(activeFilterCount(EMPTY_FILTERS)).toBe(0)
  expect(activeFilterCount({ ...EMPTY_FILTERS, q: 'x', category: 'sports', priceMax: '50' })).toBe(
    2,
  )
})
