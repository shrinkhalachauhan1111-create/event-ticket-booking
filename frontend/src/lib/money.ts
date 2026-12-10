/** multiply a decimal price string in whole cents, so 0.1 * 3 never becomes 0.30000000000000004. */
export function multiplyPrice(price: string, quantity: number): string {
  const cents = Math.round(Number(price) * 100) * quantity
  return (cents / 100).toFixed(2)
}
