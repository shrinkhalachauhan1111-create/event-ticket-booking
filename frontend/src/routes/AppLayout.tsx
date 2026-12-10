import { clsx } from 'clsx'
import { LogOut, Menu, X } from 'lucide-react'
import { useState } from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router'

import { Logo } from '../components/Logo'
import { Button } from '../components/ui/Button'
import { useAuth } from '../features/auth/authContext'

const linkClass = ({ isActive }: { isActive: boolean }) =>
  clsx(
    'rounded-lg px-3 py-2 text-sm font-semibold transition',
    isActive ? 'bg-brand-soft text-brand' : 'text-ink-muted hover:text-ink hover:bg-surface-muted',
  )

export function AppLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [menuOpen, setMenuOpen] = useState(false)

  const links = [
    { to: '/', label: 'Events', end: true },
    { to: '/bookings', label: 'My bookings', end: false },
    ...(user?.role === 'admin' ? [{ to: '/admin', label: 'Admin', end: false }] : []),
  ]

  const handleLogout = () => {
    logout()
    void navigate('/login', { replace: true })
  }

  return (
    <div className="min-h-dvh">
      <header className="bg-surface/80 border-line sticky top-0 z-30 border-b backdrop-blur">
        <div className="mx-auto flex h-16 max-w-6xl items-center gap-6 px-4">
          <NavLink to="/" aria-label="Ticketly home">
            <Logo />
          </NavLink>
          <nav aria-label="Main" className="hidden gap-1 md:flex">
            {links.map((link) => (
              <NavLink key={link.to} to={link.to} end={link.end} className={linkClass}>
                {link.label}
              </NavLink>
            ))}
          </nav>
          <div className="ml-auto hidden items-center gap-3 md:flex">
            <span className="text-ink-muted text-sm">
              <span className="text-ink font-semibold">{user?.full_name}</span>
              {user?.role === 'admin' && (
                <span className="bg-brand-soft text-brand ml-2 rounded-full px-2 py-0.5 text-xs font-bold">
                  ADMIN
                </span>
              )}
            </span>
            <Button variant="ghost" size="sm" onClick={handleLogout}>
              <LogOut aria-hidden="true" className="size-4" />
              Log out
            </Button>
          </div>
          <button
            type="button"
            className="text-ink ml-auto grid size-10 place-items-center rounded-lg md:hidden"
            aria-label={menuOpen ? 'Close menu' : 'Open menu'}
            aria-expanded={menuOpen}
            onClick={() => setMenuOpen((open) => !open)}
          >
            {menuOpen ? <X aria-hidden="true" /> : <Menu aria-hidden="true" />}
          </button>
        </div>
        {menuOpen && (
          <nav
            aria-label="Mobile"
            className="border-line flex flex-col gap-1 border-t px-4 py-3 md:hidden"
          >
            {links.map((link) => (
              <NavLink
                key={link.to}
                to={link.to}
                end={link.end}
                className={linkClass}
                onClick={() => setMenuOpen(false)}
              >
                {link.label}
              </NavLink>
            ))}
            <div className="text-ink-muted mt-2 px-3 text-sm">Signed in as {user?.email}</div>
          </nav>
        )}
      </header>
      <main className="mx-auto max-w-6xl px-4 py-8">
        <Outlet />
      </main>
    </div>
  )
}
