import { QueryClientProvider } from '@tanstack/react-query'
import { useState } from 'react'
import { BrowserRouter } from 'react-router'

import { NoticeProvider } from '../components/Notice'
import { PersonProvider } from '../features/identity/PersonProvider'
import { createQueryClient } from './queryClient'
import { AppRoutes } from './routes'

export function App() {
  const [queryClient] = useState(() => createQueryClient())

  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <NoticeProvider>
          <PersonProvider>
            <AppRoutes />
          </PersonProvider>
        </NoticeProvider>
      </BrowserRouter>
    </QueryClientProvider>
  )
}
