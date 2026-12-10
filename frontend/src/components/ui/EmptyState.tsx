import type { ReactNode } from 'react'

export function EmptyState({
  icon,
  title,
  children,
}: {
  icon: ReactNode
  title: string
  children?: ReactNode
}) {
  return (
    <div className="border-line bg-surface flex flex-col items-center rounded-3xl border border-dashed px-6 py-16 text-center">
      <div className="bg-brand-soft text-brand grid size-14 place-items-center rounded-2xl">
        {icon}
      </div>
      <h2 className="text-ink mt-4 text-lg font-bold">{title}</h2>
      {children && <div className="text-ink-muted mt-1 max-w-sm text-sm">{children}</div>}
    </div>
  )
}
