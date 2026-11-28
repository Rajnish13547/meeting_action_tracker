import { Outlet } from 'react-router'

import { NARROW_QUERY, useMediaQuery } from '../lib/useMediaQuery'
import { BottomNav } from './BottomNav'
import styles from './shell.module.css'
import { TopBar } from './TopBar'

export function AppShell() {
  const narrow = useMediaQuery(NARROW_QUERY)

  return (
    <>
      <TopBar showNav={!narrow} />
      <main className={styles.content}>
        <Outlet />
      </main>
      {narrow && <BottomNav />}
    </>
  )
}
