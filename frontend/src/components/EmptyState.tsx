import styles from './components.module.css'

export function EmptyState({ message }: { message: string }) {
  return <p className={styles.empty}>{message}</p>
}
