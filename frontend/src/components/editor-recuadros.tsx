import { useEffect, useRef, useState, type PointerEvent } from 'react'
import { ChevronLeft, ChevronRight, Move, Pin, RotateCcw, Sparkles } from 'lucide-react'

import { Button } from '@/components/ui/button'
import { Spinner } from '@/components/ui/spinner'
import type { Ajustes, Posicion } from '@/lib/ajustes'
import { PROPORCION } from '@/lib/proporcion'
import type { DatosEditor, PyApi } from '@/lib/pywebview'
import { cn } from '@/lib/utils'

interface Props {
  api: PyApi | null
  ajustes: Ajustes
  indice: number // foto que contiene el recuadro (1..n-1)
  onCambiarIndice: (indice: number) => void
  onFijar: (indice: number, posicion: Posicion | null) => void
}

const porcentaje = (v: number) => `${v * 100}%`

/** Muestra la foto `indice` con el recuadro de la foto anterior adentro y deja arrastrarlo. */
export function EditorRecuadros({ api, ajustes, indice, onCambiarIndice, onFijar }: Props) {
  const [datos, setDatos] = useState<DatosEditor | null>(null)
  const [cargando, setCargando] = useState(false)
  const [arrastre, setArrastre] = useState<Posicion | null>(null)
  const marco = useRef<HTMLDivElement>(null)
  const agarre = useRef<{ dx: number; dy: number } | null>(null)
  const pedido = useRef(0)

  const total = ajustes.fotos.length
  const fija = ajustes.recuadros[indice] ?? null

  // Solo estos ajustes cambian lo que muestra el editor.
  const clave = JSON.stringify([
    ajustes.fotos,
    ajustes.recuadros,
    ajustes.formato,
    ajustes.escala,
    ajustes.evitarCaras,
    ajustes.semilla,
    indice,
  ])

  useEffect(() => {
    if (!api || indice < 1 || indice >= total) return
    const id = ++pedido.current
    setCargando(true)
    const temporizador = setTimeout(async () => {
      const resultado = await api.editor_recuadro(ajustes, indice)
      if (id !== pedido.current) return
      setDatos(resultado)
      setCargando(false)
    }, 120)
    return () => clearTimeout(temporizador)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [api, clave])

  const escala = datos?.escala ?? ajustes.escala
  const margen = datos?.margen ?? 0.015
  const limite = 1 - escala - margen
  const posicion = arrastre ?? fija ?? datos?.posicion ?? null

  function aNormalizado(e: PointerEvent): Posicion | null {
    const caja = marco.current?.getBoundingClientRect()
    if (!caja || !agarre.current) return null
    const x = (e.clientX - caja.left) / caja.width - agarre.current.dx
    const y = (e.clientY - caja.top) / caja.height - agarre.current.dy
    return [Math.min(Math.max(x, margen), limite), Math.min(Math.max(y, margen), limite)]
  }

  function alApretar(e: PointerEvent<HTMLDivElement>) {
    const caja = marco.current?.getBoundingClientRect()
    if (!caja || !posicion) return
    try {
      e.currentTarget.setPointerCapture(e.pointerId) // sigue el arrastre aunque el mouse salga
    } catch {
      // puntero que ya no está activo: se arrastra igual mientras esté encima
    }
    agarre.current = {
      dx: (e.clientX - caja.left) / caja.width - posicion[0],
      dy: (e.clientY - caja.top) / caja.height - posicion[1],
    }
    setArrastre(posicion)
  }

  function alMover(e: PointerEvent<HTMLDivElement>) {
    if (!agarre.current) return
    const nueva = aNormalizado(e)
    if (nueva) setArrastre(nueva)
  }

  function alSoltar(e: PointerEvent<HTMLDivElement>) {
    if (!agarre.current) return
    const final = aNormalizado(e) ?? arrastre
    agarre.current = null
    setArrastre(null)
    if (final) onFijar(indice, final)
  }

  return (
    <>
      <div className="flex min-h-0 w-full flex-1 items-center justify-center [container-type:size]">
        <div
          className={cn(
            'relative overflow-hidden rounded-xl bg-card ring-1 ring-border',
            PROPORCION[ajustes.formato],
          )}
        >
          {total < 2 && (
            <div className="flex size-full items-center justify-center p-6 text-center text-sm text-muted-foreground">
              Agregá al menos 2 fotos para acomodar los recuadros.
            </div>
          )}
          {datos?.fondo && (
            <div ref={marco} className="relative size-full select-none">
              <img src={datos.fondo} alt="" className="size-full object-cover" draggable={false} />

              {datos.caras?.map(([x0, y0, x1, y1], i) => (
                <div
                  key={i}
                  className="pointer-events-none absolute rounded-md border-2 border-dashed border-[oklch(0.8_0.16_85)]"
                  style={{
                    left: porcentaje(x0),
                    top: porcentaje(y0),
                    width: porcentaje(x1 - x0),
                    height: porcentaje(y1 - y0),
                  }}
                />
              ))}

              {posicion && datos.interior && (
                <div
                  role="slider"
                  aria-label="Posición del recuadro"
                  aria-valuetext={`${Math.round(posicion[0] * 100)} %, ${Math.round(posicion[1] * 100)} %`}
                  tabIndex={0}
                  onPointerDown={alApretar}
                  onPointerMove={alMover}
                  onPointerUp={alSoltar}
                  onPointerCancel={alSoltar}
                  className="group absolute cursor-grab touch-none shadow-[0_8px_24px_oklch(0_0_0/0.5)] ring-2 ring-[oklch(1_0_0)] active:cursor-grabbing"
                  style={{
                    left: porcentaje(posicion[0]),
                    top: porcentaje(posicion[1]),
                    width: porcentaje(escala),
                    height: porcentaje(escala),
                  }}
                >
                  <img src={datos.interior} alt="" className="size-full object-cover" draggable={false} />
                  <span className="absolute inset-0 flex items-center justify-center bg-[oklch(0_0_0/0.35)] opacity-0 transition-opacity group-hover:opacity-100">
                    <Move className="size-5 text-[oklch(1_0_0)]" />
                  </span>
                </div>
              )}
            </div>
          )}

          {datos?.error && (
            <div className="flex size-full items-center justify-center p-6 text-center text-sm text-destructive">
              {datos.error}
            </div>
          )}

          {cargando && !datos && total >= 2 && (
            <div className="flex size-full items-center justify-center">
              <Spinner className="size-5" />
            </div>
          )}
        </div>
      </div>

      {total >= 2 && (
        <div className="flex w-full max-w-2xl items-center justify-between gap-2">
          <div className="flex items-center gap-1">
            <Button
              size="icon-sm"
              variant="secondary"
              aria-label="Recuadro anterior"
              disabled={indice <= 1}
              onClick={() => onCambiarIndice(indice - 1)}
            >
              <ChevronLeft />
            </Button>
            <span className="px-2 text-xs tabular-nums">
              Foto {indice} dentro de la foto {indice + 1}
            </span>
            <Button
              size="icon-sm"
              variant="secondary"
              aria-label="Recuadro siguiente"
              disabled={indice >= total - 1}
              onClick={() => onCambiarIndice(indice + 1)}
            >
              <ChevronRight />
            </Button>
          </div>

          <div className="flex items-center gap-2">
            {cargando && datos && <Spinner className="size-3 text-muted-foreground" />}
            {fija ? (
              <>
                <span className="flex items-center gap-1 text-xs">
                  <Pin className="size-3" /> Fijado a mano
                </span>
                <Button size="sm" variant="secondary" onClick={() => onFijar(indice, null)}>
                  <RotateCcw />
                  Automático
                </Button>
              </>
            ) : (
              <span className="flex items-center gap-1 text-xs text-muted-foreground">
                <Sparkles className="size-3" />
                {ajustes.evitarCaras ? 'Automático, esquivando caras' : 'Automático'}
              </span>
            )}
          </div>
        </div>
      )}
      <p className="h-4 text-xs text-muted-foreground">
        Arrastrá el recuadro para moverlo. Las líneas punteadas marcan las caras detectadas.
      </p>
    </>
  )
}
