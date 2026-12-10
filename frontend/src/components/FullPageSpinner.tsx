import { Spinner } from './ui/Spinner'

export function FullPageSpinner() {
  return (
    <div className="text-brand grid min-h-[60vh] place-items-center">
      <Spinner className="size-8" label="Loading" />
    </div>
  )
}
