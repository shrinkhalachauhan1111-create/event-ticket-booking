import { Ticket } from 'lucide-react'

export function Logo() {
  return (
    <span className="text-ink inline-flex items-center gap-2 text-lg font-extrabold tracking-tight">
      <span className="bg-brand dark:text-canvas grid size-8 place-items-center rounded-lg text-white">
        <Ticket aria-hidden="true" className="size-4.5" />
      </span>
      Ticketly
    </span>
  )
}
