import { CircleCheck, Download, FolderOpen, X } from 'lucide-react'

import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'
import type { EstadoExportacion } from '@/lib/pywebview'

interface Props {
  estado: EstadoExportacion
  puedeExportar: boolean
  onExportar: () => void
  onCancelar: () => void
  onMostrar: (ruta: string) => void
}

export function BarraExportar({ estado, puedeExportar, onExportar, onCancelar, onMostrar }: Props) {
  if (estado.estado === 'exportando') {
    const total = estado.total ?? 0
    const porcentaje = total ? Math.round(((estado.hecho ?? 0) / total) * 100) : 0
    return (
      <div className="flex items-center gap-3">
        <span className="text-xs text-muted-foreground">Exportando</span>
        <Progress value={porcentaje} className="w-40" />
        <span className="w-9 font-mono text-xs tabular-nums">{porcentaje}%</span>
        <Button size="sm" variant="ghost" onClick={onCancelar}>
          <X />
          Cancelar
        </Button>
      </div>
    )
  }

  return (
    <div className="flex items-center gap-3">
      {estado.estado === 'listo' && estado.ruta && (
        <>
          <span className="flex items-center gap-1.5 text-xs text-muted-foreground">
            <CircleCheck className="size-3.5" />
            Video listo
          </span>
          <Button size="sm" variant="outline" onClick={() => onMostrar(estado.ruta!)}>
            <FolderOpen />
            Mostrar en carpeta
          </Button>
        </>
      )}
      {estado.estado === 'error' && (
        <span className="max-w-80 truncate text-xs text-destructive" title={estado.error}>
          {estado.error}
        </span>
      )}
      {estado.estado === 'cancelado' && (
        <span className="text-xs text-muted-foreground">Exportación cancelada</span>
      )}
      <Button size="sm" onClick={onExportar} disabled={!puedeExportar}>
        <Download />
        Exportar MP4
      </Button>
    </div>
  )
}
