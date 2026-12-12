import type { ReactNode } from 'react'
import { Clapperboard, Crop, Play } from 'lucide-react'

import { Spinner } from '@/components/ui/spinner'
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group'
import type { Formato } from '@/lib/ajustes'
import { PROPORCION } from '@/lib/proporcion'
import { cn } from '@/lib/utils'

export type Modo = 'previa' | 'recuadros'

interface Props {
  modo: Modo
  onModo: (modo: Modo) => void
  editor: ReactNode
  formato: Formato
  url: string | null
  cargando: boolean
  error: string | null
  cantidadFotos: number
}

export function VistaPrevia({ modo, onModo, editor, formato, url, cargando, error, cantidadFotos }: Props) {
  return (
    <section className="flex min-h-0 min-w-0 flex-col items-center justify-center gap-3 bg-[oklch(0.12_0_0)] px-8 pt-4 pb-8">
      <ToggleGroup
        variant="outline"
        spacing={0}
        size="sm"
        value={[modo]}
        onValueChange={(v) => v[0] && onModo(v[0] as Modo)}
      >
        <ToggleGroupItem value="previa" className="px-3">
          <Play />
          Vista previa
        </ToggleGroupItem>
        <ToggleGroupItem value="recuadros" className="px-3">
          <Crop />
          Acomodar recuadros
        </ToggleGroupItem>
      </ToggleGroup>
      {modo === 'recuadros' ? (
        editor
      ) : (
        <>
          <div className="flex min-h-0 w-full flex-1 items-center justify-center [container-type:size]">
            <div
              className={cn(
                'relative overflow-hidden rounded-xl bg-card ring-1 ring-border transition-[aspect-ratio]',
                PROPORCION[formato],
              )}
            >
              {url && (
                <video
                  key={url}
                  src={url}
                  className="size-full object-contain"
                  autoPlay
                  loop
                  muted
                  playsInline
                  controls
                />
              )}

              {!url && !cargando && (
                <div className="flex size-full flex-col items-center justify-center gap-2 p-6 text-center text-sm text-muted-foreground">
                  <Clapperboard className="size-8" />
                  {cantidadFotos < 2
                    ? 'Agregá al menos 2 fotos para ver la vista previa.'
                    : 'Preparando la vista previa…'}
                </div>
              )}

              {cargando && (
                <div className="absolute inset-x-0 top-0 flex justify-center p-3">
                  <span className="flex items-center gap-2 rounded-full bg-background/80 px-3 py-1 text-xs text-muted-foreground backdrop-blur">
                    <Spinner className="size-3" />
                    Generando vista previa
                  </span>
                </div>
              )}
            </div>
          </div>
          <p className="h-4 text-xs text-destructive">{error}</p>
        </>
      )}
    </section>
  )
}
