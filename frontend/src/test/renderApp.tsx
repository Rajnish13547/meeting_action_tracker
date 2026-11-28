import { AppRoutes } from '../app/routes'
import { PersonProvider } from '../features/identity/PersonProvider'
import { renderWithProviders } from './renderWithProviders'

/** The whole application at a route, optionally with a name already entered. */
export function renderApp(options: { route?: string; name?: string } = {}) {
  return renderWithProviders(
    <PersonProvider>
      <AppRoutes />
    </PersonProvider>,
    options,
  )
}
