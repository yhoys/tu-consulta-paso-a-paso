const FECHA_ISO = /^(\d{4})-(\d{2})-(\d{2})$/
const formato = new Intl.DateTimeFormat('es-CO', {
  weekday: 'long',
  day: 'numeric',
  month: 'long',
  year: 'numeric',
  timeZone: 'UTC',
})

/** "2027-01-12" se escribe "Martes 12 de enero de 2027". Cualquier otro texto queda como llega. */
export function formatearFecha(texto: string): string {
  if (!FECHA_ISO.test(texto)) return texto
  const fecha = new Date(`${texto}T00:00:00Z`)
  if (Number.isNaN(fecha.getTime())) return texto
  const partes = Object.fromEntries(formato.formatToParts(fecha).map((p) => [p.type, p.value]))
  const dia = partes.weekday.charAt(0).toUpperCase() + partes.weekday.slice(1)
  return `${dia} ${partes.day} de ${partes.month} de ${partes.year}`
}
