# 04 — Frontend (React + Tailwind SPA)

## 1. Scaffold (`frontend/`)
- [x] `npm create vite@latest frontend -- --template react-ts`.
- [x] Tailwind CSS v4 via `@tailwindcss/vite`, with design tokens defined in `src/index.css` and dark mode support.
- [x] Runtime libraries:
  - `react-router`
  - `@tanstack/react-query`
  - `react-hook-form`, `zod`, `@hookform/resolvers`
  - `sonner` (toasts)
  - `lucide-react` (icons)
- [x] Dev tools:
  - `vitest`, `@vitest/coverage-v8`, `jsdom`
  - `@testing-library/react`, `@testing-library/user-event`, `@testing-library/jest-dom`
  - `msw`
- [x] Lint and format:
  - oxlint (see deviations) with react-hooks, jsx-a11y and import rules
  - Prettier
  - `tsconfig` with `"strict": true`
- [x] npm scripts: `dev`, `build`, `lint`, `typecheck`, `test`, `test:coverage`.
- [x] Vite dev proxy sends `/api` to `http://localhost:8000`. Set `VITE_API_URL` for deployed builds.

## 2. Structure
```
src/
  api/          client.ts (fetch wrapper: bearer token, error contract -> ApiError, 401 -> logout), types.ts
  features/
    auth/       AuthProvider, useAuth, LoginPage, RegisterPage, schemas.ts
    events/     EventsPage, EventCard, EventFilters, BookDialog, useEvents, eventRules.ts
    bookings/   MyBookingsPage, BookingRow, useBookings
    admin/      AdminEventsPage, EventForm, AddSeatsDialog, DeleteEventDialog
  components/ui Button, Input, Select, Dialog, Badge, Skeleton, EmptyState
  routes/       router.tsx, ProtectedRoute, AdminRoute, AppLayout (navbar)
  test/         setup.ts, msw handlers, render helpers
```
- [x] Keep pure rules in plain functions so they can be unit-tested on their own:
  - `isBookable(event, now)`: false when sold out or the event has started
  - `canCancel(booking)`
  - `buildSearchParams(filters)`

## 3. TDD order (tests first, then the component)
- [x] `eventRules.test.ts`:
  - sold out → not bookable
  - started → not bookable
  - future with seats → bookable
- [x] `buildSearchParams.test.ts`: empty filters are left out, and dates are serialised to ISO.
- [x] `LoginPage.test.tsx`:
  - validation messages
  - a successful login stores the token and redirects
  - an API error shows a message
- [x] `RegisterPage.test.tsx`: password rules and duplicate email.
- [x] `EventCard.test.tsx`:
  - the Book button is disabled and labelled "Sold out" or "Started"
  - the stepper stays between 1 and the seats available
- [x] `BookDialog.test.tsx`: shows the total price and refreshes the events list on success.
- [x] `MyBookingsPage.test.tsx`:
  - Cancel appears only when `can_cancel` is true
  - cancelling updates the status
- [x] `AdminRoute.test.tsx`: a non-admin is redirected.
- [x] `EventForm.test.tsx`: validation, and a 409 error for a taken code is shown on the code field.

## 4. Pages and UX
- [x] Auth pages: a centred card, password visibility toggle, inline errors.
- [x] Events dashboard:
  - hero header
  - sticky search bar and collapsible filter panel (category chips, venue, date range, price range)
  - responsive card grid, 1, 2 or 3 columns depending on width
  - category colour accent, date badge, seats-left meter, price
- [x] Book dialog: quantity stepper, live total, confirm button, success toast.
- [x] My Bookings: a list or table showing status pill, tickets, total, booked date, and a Cancel button with a confirmation.
- [x] Admin:
  - events table with Edit, Add seats and Delete actions
  - create/edit form in a dialog
  - delete confirmation
- [x] Throughout:
  - loading skeletons and empty states
  - keyboard-accessible dialogs with focus trap
  - `aria-*` labels
  - colour contrast at WCAG AA level
  - mobile navigation menu

## Done when
`npm run lint && npm run typecheck && npm run test:coverage && npm run build` is green, and the full flow works against the real backend in the browser.

## Deviations from the plan
- The current Vite template ships **oxlint** and TypeScript 7. typescript-eslint may not support TS 7 yet, so linting uses oxlint with the correctness and suspicious categories as errors, plus react-hooks, jsx-a11y, import and vitest rules.
- Pages live at `/` (events), `/bookings` and `/admin`. Login and register are guest-only routes.
