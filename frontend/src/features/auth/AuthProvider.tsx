import { useQueryClient } from '@tanstack/react-query'
import { type ReactNode, useCallback, useEffect, useMemo, useState } from 'react'

import { setUnauthorizedHandler, tokenStore } from '../../api/client'
import { api } from '../../api/endpoints'
import type { User } from '../../api/types'
import { AuthContext, type AuthContextValue, type AuthStatus } from './authContext'

/** owns the session: restores it from the stored token, and exposes login/register/logout. */
export function AuthProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient()
  const [user, setUser] = useState<User | null>(null)
  const [status, setStatus] = useState<AuthStatus>(() =>
    tokenStore.get() ? 'loading' : 'anonymous',
  )

  const logout = useCallback(() => {
    tokenStore.clear()
    setUser(null)
    setStatus('anonymous')
    // drop cached data so the next user never sees the previous user's bookings
    queryClient.clear()
  }, [queryClient])

  useEffect(() => {
    setUnauthorizedHandler(logout)
    return () => setUnauthorizedHandler(null)
  }, [logout])

  useEffect(() => {
    if (status !== 'loading') return
    let active = true
    api
      .me()
      .then((me) => {
        if (!active) return
        setUser(me)
        setStatus('authenticated')
      })
      .catch(() => {
        if (active) logout()
      })
    return () => {
      active = false
    }
  }, [status, logout])

  const login = useCallback(async (email: string, password: string) => {
    const session = await api.login(email, password)
    tokenStore.set(session.access_token)
    setUser(session.user)
    setStatus('authenticated')
  }, [])

  const register = useCallback(
    async (fullName: string, email: string, password: string) => {
      await api.register({ full_name: fullName, email, password })
      await login(email, password)
    },
    [login],
  )

  const value = useMemo<AuthContextValue>(
    () => ({ status, user, login, register, logout }),
    [status, user, login, register, logout],
  )
  return <AuthContext value={value}>{children}</AuthContext>
}
