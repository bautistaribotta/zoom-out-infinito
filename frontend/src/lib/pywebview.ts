// Tipos y acceso al puente que expone pywebview (clase Api en app.py)
import type { Ajustes } from '@/lib/ajustes'

export interface FotoElegida {
  ruta: string
  nombre: string
  miniatura: string // data URL JPEG
}

export interface ResultadoPrevia {
  video?: string // MP4 en base64
  duracion?: number
  error?: string
}

export interface EstadoExportacion {
  estado: 'inactivo' | 'exportando' | 'listo' | 'cancelado' | 'error'
  hecho?: number
  total?: number
  ruta?: string
  error?: string
}

export interface PyApi {
  version(): Promise<string>
  elegir_fotos(): Promise<FotoElegida[]>
  previsualizar(ajustes: Ajustes): Promise<ResultadoPrevia | null>
  exportar(ajustes: Ajustes): Promise<{ iniciado: boolean; ruta?: string; error?: string }>
  estado_exportacion(): Promise<EstadoExportacion>
  cancelar_exportacion(): Promise<void>
  mostrar_en_carpeta(ruta: string): Promise<void>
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

/** Convierte el MP4 en base64 que devuelve Python en una URL reproducible. */
export function base64AUrlVideo(base64: string): string {
  const binario = atob(base64)
  const bytes = new Uint8Array(binario.length)
  for (let i = 0; i < binario.length; i++) bytes[i] = binario.charCodeAt(i)
  return URL.createObjectURL(new Blob([bytes], { type: 'video/mp4' }))
}
