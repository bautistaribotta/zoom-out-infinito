// Ajustes del video. Se mandan tal cual a Python (ver src/zoom_out_infinito/ajustes.py).

export type Formato = 'vertical' | 'cuadrado' | 'horizontal'
export type Suavizado = 'continuo' | 'suave'
export type PosicionTexto = 'arriba' | 'centro' | 'abajo'

export interface Ajustes {
  fotos: string[]
  formato: Formato
  duracion: number
  escala: number
  suavizado: Suavizado
  semilla: number
  marco: boolean
  grosorMarco: number
  colorMarco: string
  texto: {
    contenido: string
    posicion: PosicionTexto
    tamano: number
    color: string
  }
}

export const AJUSTES_INICIALES: Omit<Ajustes, 'fotos'> = {
  formato: 'vertical',
  duracion: 1.8,
  escala: 0.32,
  suavizado: 'continuo',
  semilla: 0,
  marco: true,
  grosorMarco: 0.015,
  colorMarco: 'oklch(1 0 0)',
  texto: {
    contenido: '',
    posicion: 'centro',
    tamano: 0.1,
    color: 'oklch(1 0 0)',
  },
}

// Las clases tienen que estar escritas completas para que Tailwind las detecte.
export const COLORES: { nombre: string; valor: string; clase: string }[] = [
  { nombre: 'Blanco', valor: 'oklch(1 0 0)', clase: 'bg-[oklch(1_0_0)]' },
  { nombre: 'Negro', valor: 'oklch(0 0 0)', clase: 'bg-[oklch(0_0_0)]' },
  { nombre: 'Crema', valor: 'oklch(0.95 0.04 90)', clase: 'bg-[oklch(0.95_0.04_90)]' },
  { nombre: 'Amarillo', valor: 'oklch(0.9 0.17 100)', clase: 'bg-[oklch(0.9_0.17_100)]' },
  { nombre: 'Rosa', valor: 'oklch(0.78 0.14 350)', clase: 'bg-[oklch(0.78_0.14_350)]' },
  { nombre: 'Celeste', valor: 'oklch(0.8 0.11 230)', clase: 'bg-[oklch(0.8_0.11_230)]' },
]

export const FORMATOS: { valor: Formato; nombre: string; detalle: string }[] = [
  { valor: 'vertical', nombre: 'Vertical', detalle: '9:16' },
  { valor: 'cuadrado', nombre: 'Cuadrado', detalle: '1:1' },
  { valor: 'horizontal', nombre: 'Horizontal', detalle: '16:9' },
]
