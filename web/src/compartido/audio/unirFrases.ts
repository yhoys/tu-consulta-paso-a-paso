/** Junta los textos de una pantalla para leerlos en voz alta, con pausa entre cada uno. */
export const unirFrases = (partes: string[]) =>
  partes
    .map((parte) => parte.trim())
    .filter(Boolean)
    .map((parte) => (/[.?!:]$/.test(parte) ? parte : `${parte}.`))
    .join(' ')
