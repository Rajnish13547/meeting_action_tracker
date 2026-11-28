import { useMutation } from '@tanstack/react-query'

import { peopleApi } from '../../api/peopleApi'

export function useEnterName() {
  return useMutation({ mutationFn: (name: string) => peopleApi.enterName(name) })
}
