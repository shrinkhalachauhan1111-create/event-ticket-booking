/** convert between api instants (iso, utc) and <input type="datetime-local"> values (local wall time). */

const pad = (n: number) => String(n).padStart(2, '0')

export function toLocalInput(iso: string): string {
  const date = new Date(iso)
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`
}

export function fromLocalInput(value: string): string {
  // the browser's time zone gives the wall time an offset; the api receives an unambiguous utc instant
  return new Date(value).toISOString()
}
