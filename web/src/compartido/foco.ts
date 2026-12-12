/**
 * El foco salta al título solo después de una acción de la persona (cambiar de paso, reintentar).
 * En la primera carga no se mueve, para no saltarse el aviso de demostración.
 */
let pendiente = false

export const marcarCambio = () => {
  pendiente = true
}

export const debeEnfocar = () => pendiente
