// Tipos y acceso al puente que expone pywebview (clase Api en app.py)

export interface PyApi {
  version(): Promise<string>
  elegir_fotos(): Promise<string[]>
}

declare global {
  interface Window {
    pywebview?: { api: PyApi }
  }
}

/** Espera a que pywebview inyecte su API. Devuelve null si no corre dentro de pywebview. */
export function obtenerApi(timeoutMs = 3000): Promise<PyApi | null> {
  if (window.pywebview?.api) return Promise.resolve(window.pywebview.api)
  return new Promise((resolve) => {
    const timer = setTimeout(() => resolve(null), timeoutMs)
    window.addEventListener(
      'pywebviewready',
      () => {
        clearTimeout(timer)
        resolve(window.pywebview?.api ?? null)
      },
      { once: true },
    )
  })
}
