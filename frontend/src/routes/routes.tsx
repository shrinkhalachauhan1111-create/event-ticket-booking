import type { RouteObject } from 'react-router'

import { AdminEventsPage } from '../features/admin/AdminEventsPage'
import { LoginPage } from '../features/auth/LoginPage'
import { RegisterPage } from '../features/auth/RegisterPage'
import { MyBookingsPage } from '../features/bookings/MyBookingsPage'
import { EventsPage } from '../features/events/EventsPage'
import { AppLayout } from './AppLayout'
import { GuestOnly, RequireAdmin, RequireAuth } from './guards'
import { NotFoundPage } from './NotFoundPage'

/** the route tree, shared by the browser router and the tests' memory router. */
export const routes: RouteObject[] = [
  {
    element: <GuestOnly />,
    children: [
      { path: '/login', element: <LoginPage /> },
      { path: '/register', element: <RegisterPage /> },
    ],
  },
  {
    element: <RequireAuth />,
    children: [
      {
        element: <AppLayout />,
        children: [
          { path: '/', element: <EventsPage /> },
          { path: '/bookings', element: <MyBookingsPage /> },
          {
            element: <RequireAdmin />,
            children: [{ path: '/admin', element: <AdminEventsPage /> }],
          },
          { path: '*', element: <NotFoundPage /> },
        ],
      },
    ],
  },
]
