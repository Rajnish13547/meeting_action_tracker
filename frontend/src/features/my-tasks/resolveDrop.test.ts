import { describe, expect, it } from 'vitest'

import { aMyTask } from '../../test/factories'
import { resolveDrop } from './resolveDrop'

const tasks = [aMyTask({ id: 11, status: 'TODO' }), aMyTask({ id: 12, canChangeStatus: false })]

describe('resolveDrop', () => {
  it('changes the status when a task is dropped on another column', () => {
    expect(resolveDrop(11, 'IN_PROGRESS', tasks)).toEqual({ taskId: 11, status: 'IN_PROGRESS' })
    expect(resolveDrop(11, 'COMPLETED', tasks)).toEqual({ taskId: 11, status: 'COMPLETED' })
  })

  it.each([
    ['outside every column', 11, undefined],
    ['on its own column', 11, 'TODO'],
    ['on something that is not a column', 11, 'DONE'],
    ['for an unknown task', 99, 'COMPLETED'],
    ['for a task the person may not change', 12, 'COMPLETED'],
  ])('ignores a drop %s', (_case, taskId, column) => {
    expect(resolveDrop(taskId, column, tasks)).toBeNull()
  })
})
