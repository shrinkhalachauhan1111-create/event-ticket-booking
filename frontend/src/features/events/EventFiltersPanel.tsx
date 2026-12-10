import { clsx } from 'clsx'
import { Search, SlidersHorizontal } from 'lucide-react'
import { useId, useState } from 'react'

import { CATEGORIES, type Category } from '../../api/types'
import { Button } from '../../components/ui/Button'
import { TextField } from '../../components/ui/TextField'
import { CATEGORY_STYLES } from './categoryStyles'
import { EMPTY_FILTERS, type EventFilters, activeFilterCount } from './searchParams'

interface Props {
  filters: EventFilters
  onChange: (filters: EventFilters) => void
}

export function EventFiltersPanel({ filters, onChange }: Props) {
  const [open, setOpen] = useState(false)
  const panelId = useId()
  const count = activeFilterCount(filters)
  const set = <K extends keyof EventFilters>(key: K, value: EventFilters[K]) =>
    onChange({ ...filters, [key]: value })

  return (
    <section
      aria-label="Search and filters"
      className="bg-surface border-line rounded-3xl border p-3 shadow-sm"
    >
      <div className="flex gap-2">
        <label className="relative flex-1">
          <span className="sr-only">Search events</span>
          <Search
            aria-hidden="true"
            className="text-ink-muted absolute top-1/2 left-3.5 size-4 -translate-y-1/2"
          />
          <input
            type="search"
            value={filters.q}
            onChange={(e) => set('q', e.target.value)}
            placeholder="Search by event name…"
            className="bg-surface-muted text-ink placeholder:text-ink-muted/80 focus:ring-brand/30 h-11 w-full rounded-2xl pr-3 pl-10 text-sm focus:ring-4 focus:outline-none"
          />
        </label>
        <Button
          variant="secondary"
          className="h-11 rounded-2xl"
          aria-expanded={open}
          aria-controls={panelId}
          onClick={() => setOpen((o) => !o)}
        >
          <SlidersHorizontal aria-hidden="true" className="size-4" />
          Filters
          {count > 0 && (
            <span className="bg-brand dark:text-canvas grid size-5 place-items-center rounded-full text-[11px] text-white">
              {count}
            </span>
          )}
        </Button>
      </div>

      {open && (
        <div id={panelId} className="grid gap-5 px-1 pt-5 pb-2">
          <fieldset>
            <legend className="text-ink mb-2 text-sm font-medium">Category</legend>
            <div className="flex flex-wrap gap-2">
              {(['', ...CATEGORIES] as const).map((category) => (
                <CategoryChip
                  key={category || 'all'}
                  category={category}
                  checked={filters.category === category}
                  onSelect={() => set('category', category)}
                />
              ))}
            </div>
          </fieldset>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
            <TextField
              label="Venue"
              className="lg:col-span-1"
              value={filters.venue}
              onChange={(e) => set('venue', e.target.value)}
              placeholder="Any venue"
            />
            <TextField
              label="From"
              type="date"
              value={filters.dateFrom}
              onChange={(e) => set('dateFrom', e.target.value)}
            />
            <TextField
              label="To"
              type="date"
              min={filters.dateFrom || undefined}
              value={filters.dateTo}
              onChange={(e) => set('dateTo', e.target.value)}
            />
            <TextField
              label="Min price (₹)"
              type="number"
              min={0}
              inputMode="decimal"
              value={filters.priceMin}
              onChange={(e) => set('priceMin', e.target.value)}
            />
            <TextField
              label="Max price (₹)"
              type="number"
              min={0}
              inputMode="decimal"
              value={filters.priceMax}
              onChange={(e) => set('priceMax', e.target.value)}
            />
          </div>
          {count > 0 && (
            <Button
              variant="ghost"
              size="sm"
              className="justify-self-start"
              onClick={() => onChange({ ...EMPTY_FILTERS, q: filters.q })}
            >
              Reset filters
            </Button>
          )}
        </div>
      )}
    </section>
  )
}

function CategoryChip({
  category,
  checked,
  onSelect,
}: {
  category: Category | ''
  checked: boolean
  onSelect: () => void
}) {
  const label = category ? CATEGORY_STYLES[category].label : 'All'
  return (
    <label
      className={clsx(
        'has-focus-visible:ring-brand/40 cursor-pointer rounded-full border px-3.5 py-1.5 text-sm font-semibold transition has-focus-visible:ring-4',
        checked
          ? 'border-brand bg-brand dark:text-canvas text-white'
          : 'border-line text-ink-muted hover:text-ink',
      )}
    >
      <input
        type="radio"
        name="category"
        className="sr-only"
        checked={checked}
        onChange={onSelect}
      />
      {label}
    </label>
  )
}
