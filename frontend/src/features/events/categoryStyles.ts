import type { Category } from '../../api/types'

/** each category gets a consistent accent so cards are scannable at a glance. */
export const CATEGORY_STYLES: Record<Category, { label: string; badge: string; gradient: string }> =
  {
    concert: {
      label: 'Concert',
      badge: 'bg-fuchsia-500/12 text-fuchsia-600 dark:text-fuchsia-300',
      gradient: 'from-fuchsia-500 to-pink-500',
    },
    conference: {
      label: 'Conference',
      badge: 'bg-sky-500/12 text-sky-600 dark:text-sky-300',
      gradient: 'from-sky-500 to-indigo-500',
    },
    sports: {
      label: 'Sports',
      badge: 'bg-emerald-500/12 text-emerald-600 dark:text-emerald-300',
      gradient: 'from-emerald-500 to-teal-500',
    },
    theatre: {
      label: 'Theatre',
      badge: 'bg-amber-500/14 text-amber-700 dark:text-amber-300',
      gradient: 'from-amber-500 to-orange-500',
    },
    other: {
      label: 'Other',
      badge: 'bg-slate-500/12 text-slate-600 dark:text-slate-300',
      gradient: 'from-slate-500 to-slate-700',
    },
  }
