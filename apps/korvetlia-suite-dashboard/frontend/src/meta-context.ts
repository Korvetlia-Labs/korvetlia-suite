import { createContext, useContext } from 'react';
import type { MetaResponse } from './types';

export const MetaContext = createContext<MetaResponse | null>(null);

export function useMeta(): MetaResponse {
  const m = useContext(MetaContext);
  if (!m) throw new Error('Metadados ainda não carregados.');
  return m;
}
