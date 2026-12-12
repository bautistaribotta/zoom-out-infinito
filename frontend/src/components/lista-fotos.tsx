import {
  DndContext,
  KeyboardSensor,
  PointerSensor,
  closestCenter,
  useSensor,
  useSensors,
  type DragEndEvent,
} from '@dnd-kit/core'
import {
  SortableContext,
  arrayMove,
  sortableKeyboardCoordinates,
  useSortable,
  verticalListSortingStrategy,
} from '@dnd-kit/sortable'
import { CSS } from '@dnd-kit/utilities'
import { GripVertical, ImagePlus, Images, Pin, ScanFace, X } from 'lucide-react'

import { Button } from '@/components/ui/button'
import { ScrollArea } from '@/components/ui/scroll-area'
import type { Posicion } from '@/lib/ajustes'
import type { FotoElegida } from '@/lib/pywebview'
import { cn } from '@/lib/utils'

export interface Foto extends FotoElegida {
  id: string
  recuadro: Posicion | null // dónde va, fijado a mano, el recuadro que esta foto contiene
}

interface Props {
  fotos: Foto[]
  onCambiar: (fotos: Foto[]) => void
  onAgregar: () => void
  cargando: boolean
  deshabilitado: boolean
  seleccionada: number | null // en el editor de recuadros
  onSeleccionar: (indice: number) => void
}

export function ListaFotos({
  fotos,
  onCambiar,
  onAgregar,
  cargando,
  deshabilitado,
  seleccionada,
  onSeleccionar,
}: Props) {
  const sensores = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 4 } }),
    useSensor(KeyboardSensor, { coordinateGetter: sortableKeyboardCoordinates }),
  )

  function alSoltar({ active, over }: DragEndEvent) {
    if (!over || active.id === over.id) return
    const desde = fotos.findIndex((f) => f.id === active.id)
    const hasta = fotos.findIndex((f) => f.id === over.id)
    onCambiar(arrayMove(fotos, desde, hasta))
  }

  return (
    <aside className="flex min-h-0 flex-col border-r border-border">
      <div className="flex items-center justify-between gap-2 px-4 py-3">
        <div>
          <h2 className="text-sm font-medium">Fotos</h2>
          <p className="text-xs text-muted-foreground">
            {fotos.length === 0 ? 'Ninguna todavía' : `${fotos.length} en orden de aparición`}
          </p>
        </div>
        <Button size="sm" variant="outline" onClick={onAgregar} disabled={deshabilitado || cargando}>
          <ImagePlus />
          {cargando ? 'Cargando…' : 'Agregar'}
        </Button>
      </div>

      {fotos.length === 0 ? (
        <button
          type="button"
          onClick={onAgregar}
          disabled={deshabilitado || cargando}
          className="mx-4 mb-4 flex flex-1 flex-col items-center justify-center gap-3 rounded-xl border border-dashed border-border text-center text-sm text-muted-foreground transition-colors hover:border-ring hover:text-foreground disabled:pointer-events-none"
        >
          <Images className="size-8" />
          <span className="max-w-48">
            Elegí tus fotos. La primera arranca en pantalla y cada una queda adentro de la siguiente.
          </span>
        </button>
      ) : (
        <ScrollArea className="min-h-0 flex-1">
          <DndContext sensors={sensores} collisionDetection={closestCenter} onDragEnd={alSoltar}>
            <SortableContext items={fotos.map((f) => f.id)} strategy={verticalListSortingStrategy}>
              <ol className="flex flex-col gap-1 px-2 pb-4">
                {fotos.map((foto, indice) => (
                  <ItemFoto
                    key={foto.id}
                    foto={foto}
                    indice={indice}
                    seleccionada={seleccionada === indice}
                    onSeleccionar={() => onSeleccionar(indice)}
                    onQuitar={() => onCambiar(fotos.filter((f) => f.id !== foto.id))}
                  />
                ))}
              </ol>
            </SortableContext>
          </DndContext>
        </ScrollArea>
      )}
    </aside>
  )
}

interface PropsItem {
  foto: Foto
  indice: number
  seleccionada: boolean
  onSeleccionar: () => void
  onQuitar: () => void
}

function ItemFoto({ foto, indice, seleccionada, onSeleccionar, onQuitar }: PropsItem) {
  const { attributes, listeners, setNodeRef, transform, transition, isDragging } = useSortable({
    id: foto.id,
  })

  return (
    <li
      ref={setNodeRef}
      // dnd-kit necesita posicionar el elemento mientras se arrastra
      style={{ transform: CSS.Transform.toString(transform), transition }}
      className={cn(
        'group flex items-center gap-2 rounded-lg p-1.5 hover:bg-muted/60',
        seleccionada && 'bg-muted ring-1 ring-ring',
        isDragging && 'relative z-10 bg-muted shadow-lg',
      )}
    >
      <button
        type="button"
        className="cursor-grab touch-none text-muted-foreground active:cursor-grabbing"
        aria-label={`Mover ${foto.nombre}`}
        {...attributes}
        {...listeners}
      >
        <GripVertical className="size-4" />
      </button>
      <span className="w-5 text-right font-mono text-xs text-muted-foreground tabular-nums">
        {indice + 1}
      </span>
      <button
        type="button"
        onClick={onSeleccionar}
        className="flex min-w-0 flex-1 items-center gap-2 text-left"
        aria-pressed={seleccionada}
      >
        <img src={foto.miniatura} alt="" className="size-11 shrink-0 rounded-md object-cover" draggable={false} />
        <span className="flex min-w-0 flex-1 flex-col gap-0.5">
          <span className="truncate text-sm">{foto.nombre}</span>
          <span className="flex items-center gap-2 text-xs text-muted-foreground">
            {foto.caras !== null && (
              <span className="flex items-center gap-1" title="Caras detectadas">
                <ScanFace className="size-3" />
                {foto.caras}
              </span>
            )}
            {foto.recuadro && (
              <span className="flex items-center gap-1" title="Recuadro acomodado a mano">
                <Pin className="size-3" />
                fijo
              </span>
            )}
          </span>
        </span>
      </button>
      <Button
        size="icon-xs"
        variant="ghost"
        className="opacity-0 group-hover:opacity-100 focus-visible:opacity-100"
        onClick={onQuitar}
        aria-label={`Quitar ${foto.nombre}`}
      >
        <X />
      </Button>
    </li>
  )
}
