import { clsx } from 'clsx'
import { type InputHTMLAttributes, type ReactNode, forwardRef, useId } from 'react'

interface TextFieldProps extends InputHTMLAttributes<HTMLInputElement> {
  label: string
  error?: string
  hint?: string
  trailing?: ReactNode
}

/** a labelled input whose error is announced to screen readers and linked via aria-describedby. */
export const TextField = forwardRef<HTMLInputElement, TextFieldProps>(function TextField(
  { label, error, hint, trailing, className, id, ...rest },
  ref,
) {
  const generated = useId()
  const inputId = id ?? generated
  const describedBy = error ? `${inputId}-error` : hint ? `${inputId}-hint` : undefined
  return (
    <div className={clsx('flex flex-col gap-1.5', className)}>
      <label htmlFor={inputId} className="text-ink text-sm font-medium">
        {label}
      </label>
      <div className="relative">
        <input
          ref={ref}
          id={inputId}
          aria-invalid={error ? true : undefined}
          aria-describedby={describedBy}
          className={clsx(
            'bg-surface text-ink h-11 w-full rounded-xl border px-3.5 text-sm transition',
            'placeholder:text-ink-muted/70 focus:ring-brand/30 focus:border-brand focus:ring-4 focus:outline-none',
            error ? 'border-danger' : 'border-line',
            trailing ? 'pr-11' : undefined,
          )}
          {...rest}
        />
        {trailing && <div className="absolute inset-y-0 right-1 flex items-center">{trailing}</div>}
      </div>
      {error ? (
        <p id={`${inputId}-error`} className="text-danger text-xs font-medium">
          {error}
        </p>
      ) : (
        hint && (
          <p id={`${inputId}-hint`} className="text-ink-muted text-xs">
            {hint}
          </p>
        )
      )}
    </div>
  )
})
