import type { ReactNode } from 'react'

import { Logo } from '../../components/Logo'

/** split layout for the auth pages: brand panel on wide screens, the form card everywhere. */
export function AuthLayout({
  title,
  subtitle,
  children,
}: {
  title: string
  subtitle: string
  children: ReactNode
}) {
  return (
    <div className="grid min-h-dvh lg:grid-cols-2">
      <aside className="relative hidden overflow-hidden bg-gradient-to-br from-indigo-600 via-violet-600 to-fuchsia-600 p-12 text-white lg:flex lg:flex-col lg:justify-between">
        <span className="inline-flex items-center gap-2 text-lg font-extrabold">Ticketly</span>
        <div>
          <p className="text-4xl leading-tight font-extrabold">
            Concerts, conferences, matches and plays. One place to book them all.
          </p>
          <p className="mt-4 max-w-md text-white/80">
            Live seat counts, instant confirmation and free cancellation until the curtain goes up.
          </p>
        </div>
        <div
          aria-hidden="true"
          className="absolute -right-24 -bottom-24 size-96 rounded-full bg-white/10 blur-2xl"
        />
      </aside>
      <main className="flex items-center justify-center px-4 py-12">
        <div className="w-full max-w-sm">
          <div className="mb-8 lg:hidden">
            <Logo />
          </div>
          <h1 className="text-ink text-2xl font-extrabold tracking-tight">{title}</h1>
          <p className="text-ink-muted mt-1.5 text-sm">{subtitle}</p>
          <div className="mt-8">{children}</div>
        </div>
      </main>
    </div>
  )
}
