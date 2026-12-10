import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, test, vi } from 'vitest'

import { Dialog } from './Dialog'

function renderDialog(onClose = vi.fn<() => void>()) {
  render(
    <>
      <button type="button">outside</button>
      <Dialog title="Settings" onClose={onClose}>
        <button type="button">first</button>
        <button type="button">last</button>
      </Dialog>
    </>,
  )
  return onClose
}

test('moves focus into the dialog and keeps tab inside it', async () => {
  const user = userEvent.setup()
  renderDialog()

  // the close button is the first focusable element, so it receives focus on open
  expect(screen.getByRole('button', { name: 'Close' })).toHaveFocus()
  await user.tab()
  await user.tab()
  expect(screen.getByRole('button', { name: 'last' })).toHaveFocus()
  await user.tab()
  expect(screen.getByRole('button', { name: 'Close' })).toHaveFocus()
  await user.tab({ shift: true })
  expect(screen.getByRole('button', { name: 'last' })).toHaveFocus()
})

test('closes from the close button and the backdrop', async () => {
  const user = userEvent.setup()
  const onClose = renderDialog()

  await user.click(screen.getByRole('button', { name: 'Close' }))
  // the backdrop is the dialog's previous sibling, hidden from assistive tech
  const backdrop = screen.getByRole('dialog').previousElementSibling
  if (backdrop) await user.click(backdrop)

  expect(onClose).toHaveBeenCalledTimes(2)
})
