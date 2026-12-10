import { Link } from 'react-router'

export function NotFoundPage() {
  return (
    <div className="py-24 text-center">
      <p className="text-brand text-sm font-bold">404</p>
      <h1 className="mt-2 text-3xl font-extrabold">Page not found</h1>
      <Link to="/" className="text-brand mt-6 inline-block font-semibold hover:underline">
        Back to events
      </Link>
    </div>
  )
}
