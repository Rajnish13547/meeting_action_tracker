import { initial, personColor } from '../lib/avatarColor'
import styles from './components.module.css'

interface AvatarProps {
  name: string
  size?: 'small' | 'regular'
}

/** Decorative: the name itself is always shown as text next to it. */
export function Avatar({ name, size = 'regular' }: AvatarProps) {
  const classes = [styles.avatar, styles[personColor(name)], size === 'small' ? styles.small : '']
  return (
    <span className={classes.join(' ')} aria-hidden="true">
      {initial(name)}
    </span>
  )
}
