import { expect, test } from 'vitest'

import { formatDateTime, formatPrice } from './format'

test('formats prices as rupees without float artefacts', () => {
  expect(formatPrice('2499.00')).toBe('₹2,499')
  expect(formatPrice('49.99')).toBe('₹49.99')
  expect(formatPrice('0.00')).toBe('Free')
})

test('formats an iso instant in the given time zone', () => {
  expect(formatDateTime('2027-01-15T14:30:00Z', 'Asia/Kolkata')).toBe('Fri, 15 Jan 2027, 8:00 pm')
})
