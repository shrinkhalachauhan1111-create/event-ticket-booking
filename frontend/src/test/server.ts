import { setupServer } from 'msw/node'

/** msw server shared by all tests; each test registers the handlers it needs with server.use(...) */
export const server = setupServer()
