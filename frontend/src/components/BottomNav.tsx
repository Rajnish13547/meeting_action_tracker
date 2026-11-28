import { MainNav } from './MainNav'
import styles from './shell.module.css'

/** Navigation for narrow screens. */
export function BottomNav() {
  return <MainNav className={styles.bottomNav} />
}
