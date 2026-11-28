import { QueryClientProvider } from '@tanstack/react-query'
import { render } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import type { ReactNode } from 'react'
import { MemoryRouter, useLocation } from 'react-router'

import { createQueryClient } from '../app/queryClient'
import { NoticeProvider } from '../components/Notice'
import { setPersonName } from '../lib/personSession'

interface RenderOptions {
  route?: string
  /** The current person; omit to start without a name. */
  name?: string
}

function LocationProbe() {
  const location = useLocation()
  return <output data-testid="location" hidden>{`${location.pathname}${location.search}`}</output>
}

export function renderWithProviders(ui: ReactNode, { route = '/', name }: RenderOptions = {}) {
  if (name) setPersonName(name)
  const queryClient = createQueryClient({ retry: false })
  const view = render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[route]}>
        <NoticeProvider>
          {ui}
          <LocationProbe />
        </NoticeProvider>
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return { ...view, queryClient, user: userEvent.setup() }
}
