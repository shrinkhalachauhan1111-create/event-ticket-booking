import { Navigate, Outlet, useLocation } from 'react-router'

import { FullPageSpinner } from '../components/FullPageSpinner'
import { useAuth } from '../features/auth/authContext'

/** pages for logged-in users; visitors are sent to /login and brought back afterwards. */
export function RequireAuth() {
  const { status } = useAuth()
  const location = useLocation()
  if (status === 'loading') return <FullPageSpinner />
  if (status === 'anonymous')
    return <Navigate to="/login" replace state={{ from: location.pathname }} />
  return <Outlet />
}

/** admin-only pages. the api enforces this too; the guard just avoids showing forms that would fail. */
export function RequireAdmin() {
  const { user } = useAuth()
  if (user?.role !== 'admin') return <Navigate to="/" replace />
  return <Outlet />
}

/** login and register make no sense once logged in. */
export function GuestOnly() {
  const { status } = useAuth()
  if (status === 'loading') return <FullPageSpinner />
  if (status === 'authenticated') return <Navigate to="/" replace />
  return <Outlet />
}
