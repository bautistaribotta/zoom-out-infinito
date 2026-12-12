import { Clapperboard } from 'lucide-react'

import { Spinner } from '@/components/ui/spinner'
import type { Formato } from '@/lib/ajustes'
import { cn } from '@/lib/utils'

// El ancho es el mayor posible sin pasarse del alto disponible (unidades de contenedor).
const PROPORCION: Record<Formato, string> = {
  vertical: 'aspect-[9/16] w-[min(100cqw,calc(100cqh*9/16))]',
  cuadrado: 'aspect-square w-[min(100cqw,100cqh)]',
  horizontal: 'aspect-[4/3] w-[min(100cqw,calc(100cqh*4/3))]',
  panoramico: 'aspect-video w-[min(100cqw,calc(100cqh*16/9))]',
}

interface Props {
  formato: Formato
  url: string | null
  cargando: boolean
  error: string | null
  cantidadFotos: number
}

export function VistaPrevia({ formato, url, cargando, error, cantidadFotos }: Props) {
  return (
    <section className="flex min-h-0 min-w-0 flex-col items-center justify-center gap-3 bg-[oklch(0.12_0_0)] p-8">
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
    </section>
  )
}
