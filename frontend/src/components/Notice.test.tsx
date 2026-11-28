import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'

import { NoticeProvider } from './Notice'
import { useNotify } from './noticeContext'

function Sender() {
  const notify = useNotify()
  return (
    <>
      <button type="button" onClick={() => notify('Task added.')}>
        Succeed
      </button>
      <button type="button" onClick={() => notify('Your change was not saved.', 'error')}>
        Fail
      </button>
    </>
  )
}

describe('NoticeProvider', () => {
  it('shows only the latest message, so that messages never pile up over the screen', async () => {
    const user = userEvent.setup()
    render(
      <NoticeProvider>
        <Sender />
      </NoticeProvider>,
    )

    await user.click(screen.getByRole('button', { name: 'Succeed' }))
    expect(screen.getByText('Task added.')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Fail' }))
    expect(screen.getByText('Your change was not saved.')).toBeInTheDocument()
    expect(screen.queryByText('Task added.')).not.toBeInTheDocument()
  })
})
