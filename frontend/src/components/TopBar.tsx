import { useNavigate } from 'react-router'

import { usePerson } from '../features/identity/personContext'
import { Avatar } from './Avatar'
import { MainNav } from './MainNav'
import styles from './shell.module.css'

export function TopBar({ showNav }: { showNav: boolean }) {
  const { name, signOut } = usePerson()
  const navigate = useNavigate()

  function switchName() {
    navigate('/enter', { replace: true })
    signOut()
  }

  return (
    <header className={styles.topBar}>
      <div className={styles.brand}>
        <span className={styles.mark} aria-hidden="true">
          M
        </span>
        <span className={styles.brandName}>Meeting Action Tracker</span>
      </div>
      {showNav && <MainNav className={styles.topNav} />}
      <div className={styles.person}>
        <Avatar name={name ?? ''} />
        <div className={styles.personText}>
          <span className={styles.personName}>{name}</span>
          <button type="button" className={styles.switch} onClick={switchName}>
            Not you? Switch
          </button>
        </div>
      </div>
    </header>
  )
}
