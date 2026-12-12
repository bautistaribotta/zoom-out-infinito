// Ajustes del video. Se mandan tal cual a Python (ver src/zoom_out_infinito/ajustes.py).
// Los valores iniciales reproducen el video de ejemplo "my 2026 in pictures".

export type Formato = 'vertical' | 'cuadrado' | 'horizontal' | 'panoramico'
export type Suavizado = 'continuo' | 'suave'
export type PosicionTexto = 'arriba' | 'centro' | 'abajo'
export type Fuente = 'inter' | 'geist'

// Posición (esquina superior izquierda, 0..1) de un recuadro acomodado a mano.
export type Posicion = [number, number]

export interface Ajustes {
  fotos: string[]
  // recuadros[j]: posición fijada a mano del recuadro que va dentro de la foto j, o null
  recuadros: (Posicion | null)[]
  evitarCaras: boolean
  formato: Formato
  duracion: number
  escala: number
  suavizado: Suavizado
  cuadroACuadro: boolean
  semilla: number
  marco: boolean
  grosorMarco: number
  colorMarco: string
  texto: {
    izquierda: string
    derecha: string
    posicion: PosicionTexto
    tamano: number
    fuente: Fuente
    color: string
  }
}

export type AjustesSinFotos = Omit<Ajustes, 'fotos' | 'recuadros'>

export const AJUSTES_INICIALES: AjustesSinFotos = {
  formato: 'horizontal',
  duracion: 1.07,
  escala: 0.29,
  suavizado: 'suave',
  cuadroACuadro: true,
  semilla: 0,
  evitarCaras: true,
  marco: false,
  grosorMarco: 0.015,
  colorMarco: 'oklch(1 0 0)',
  texto: {
    izquierda: `my ${new Date().getFullYear()}`,
    derecha: 'in pictures',
    posicion: 'centro',
    tamano: 0.052,
    fuente: 'inter',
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
  { valor: 'horizontal', nombre: 'Horizontal', detalle: '4:3' },
  { valor: 'panoramico', nombre: 'Ancho', detalle: '16:9' },
]
