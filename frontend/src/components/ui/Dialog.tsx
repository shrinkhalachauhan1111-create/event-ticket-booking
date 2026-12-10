import { X } from 'lucide-react'
import { type ReactNode, useEffect, useEffectEvent, useId, useRef } from 'react'
import { createPortal } from 'react-dom'

const FOCUSABLE =
  'button:not([disabled]), [href], input:not([disabled]), select, textarea, [tabindex]:not([tabindex="-1"])'

interface DialogProps {
  title: string
  description?: ReactNode
  onClose: () => void
  children: ReactNode
}

/** modal dialog: traps focus, closes on escape or backdrop click, and returns focus where it was. */
export function Dialog({ title, description, onClose, children }: DialogProps) {
  const titleId = useId()
  const panel = useRef<HTMLDialogElement>(null)
  // the latest onClose, readable from the mount-once effect without re-running it
  const close = useEffectEvent(onClose)

  useEffect(() => {
    const previous = document.activeElement as HTMLElement | null
    const first =
      panel.current?.querySelector<HTMLElement>('[data-autofocus]') ??
      panel.current?.querySelector<HTMLElement>(FOCUSABLE)
    first?.focus()
    const { overflow } = document.body.style
    document.body.style.overflow = 'hidden'

    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        event.stopPropagation()
        close()
      }
      if (event.key === 'Tab' && panel.current) {
        const items = [...panel.current.querySelectorAll<HTMLElement>(FOCUSABLE)]
        const [head, tail] = [items[0], items.at(-1)]
        if (!head || !tail) return
        if (event.shiftKey && document.activeElement === head) {
          event.preventDefault()
          tail.focus()
        } else if (!event.shiftKey && document.activeElement === tail) {
          event.preventDefault()
          head.focus()
        }
      }
    }
    document.addEventListener('keydown', onKeyDown)
    return () => {
      document.removeEventListener('keydown', onKeyDown)
      document.body.style.overflow = overflow
      previous?.focus()
    }
  }, [])

  return createPortal(
    <div className="fixed inset-0 z-50 flex items-end justify-center p-0 sm:items-center sm:p-4">
      <div
        aria-hidden="true"
        className="absolute inset-0 bg-black/50 backdrop-blur-sm"
        onClick={onClose}
      />
      <dialog
        ref={panel}
        open
        aria-modal="true"
        aria-labelledby={titleId}
        className="bg-surface text-ink border-line relative inset-auto m-0 max-h-[92dvh] w-full overflow-y-auto rounded-t-3xl border p-6 shadow-2xl sm:max-w-lg sm:rounded-3xl"
      >
        <div className="flex items-start justify-between gap-4">
          <div>
            <h2 id={titleId} className="text-ink text-xl font-extrabold tracking-tight">
              {title}
            </h2>
            {description && <div className="text-ink-muted mt-1 text-sm">{description}</div>}
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close"
            className="text-ink-muted hover:text-ink hover:bg-surface-muted -mt-1 -mr-2 grid size-9 shrink-0 place-items-center rounded-lg"
          >
            <X aria-hidden="true" className="size-5" />
          </button>
        </div>
        <div className="mt-5">{children}</div>
      </dialog>
    </div>,
    document.body,
  )
}
