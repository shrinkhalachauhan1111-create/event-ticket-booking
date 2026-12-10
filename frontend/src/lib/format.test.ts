import { expect, test } from 'vitest'

import { formatDateTime, formatPrice } from './format'

test('formats prices as rupees without float artefacts', () => {
  expect(formatPrice('2499.00')).toBe('₹2,499')
  expect(formatPrice('49.99')).toBe('₹49.99')
  expect(formatPrice('0.00')).toBe('Free')
})

test('formats an iso instant in the given time zone', () => {
  // punctuation comes from the runtime's icu data, so assert the parts rather than exact commas
  const text = formatDateTime('2027-01-15T14:30:00Z', 'Asia/Kolkata')

  expect(text).toMatch(/^Fri/)
  expect(text).toMatch(/15 Jan/)
  expect(text).toMatch(/2027/)
  expect(text).toMatch(/8:00\spm/i) // 14:30 utc is 20:00 in india
})
