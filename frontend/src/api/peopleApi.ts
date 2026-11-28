import { request } from './httpClient'
import type { Person, PersonCreate } from './types'

export const peopleApi = {
  enterName(name: string): Promise<Person> {
    const body: PersonCreate = { name }
    return request<Person>('/people', { method: 'POST', body })
  },
}
