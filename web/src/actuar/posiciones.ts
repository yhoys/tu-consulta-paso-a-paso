/** Pantalla de Actuar que pide la dirección (`?m=`), siempre dentro de 1..total. */
export function posicionActual(m: unknown, total: number): number {
  if (m === 'ultimo') return Math.max(total, 1)
  const pedida = Number(m)
  if (!Number.isInteger(pedida) || pedida < 1) return 1
  return Math.min(pedida, Math.max(total, 1))
}
