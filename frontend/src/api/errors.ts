export interface FieldProblem {
  field: string
  message: string
}

/** Every API failure, including an unreachable server (status 0). */
export class ApiError extends Error {
  readonly status: number
  readonly code: string
  readonly details: FieldProblem[]

  constructor(status: number, code: string, message: string, details: FieldProblem[] = []) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.details = details
  }

  fieldMessage(field: string): string | undefined {
    return this.details.find((detail) => detail.field === field)?.message
  }
}

export function isClientError(error: unknown): boolean {
  return error instanceof ApiError && error.status >= 400 && error.status < 500
}

/** The screen is out of date: the action is no longer allowed, or the record is gone. */
export function isStaleDataError(error: unknown): boolean {
  return error instanceof ApiError && (error.status === 403 || error.status === 404)
}

/** The message to show when a write fails (contracts/ui-contract.md "Error handling"). */
export function saveFailureMessage(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 404 && error.code === 'TASK_NOT_FOUND')
      return 'This task no longer exists.'
    if (isClientError(error) && error.status !== 409) return error.message
  }
  return 'Your change was not saved. Check the connection and try again.'
}
