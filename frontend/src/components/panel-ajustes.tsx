import type { ReactNode } from 'react'
import {
  AlignVerticalJustifyCenter,
  AlignVerticalJustifyEnd,
  AlignVerticalJustifyStart,
  RectangleHorizontal,
  RectangleVertical,
  Shuffle,
  Square,
} from 'lucide-react'

import { Button } from '@/components/ui/button'
import { Label } from '@/components/ui/label'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Separator } from '@/components/ui/separator'
import { Slider } from '@/components/ui/slider'
import { Switch } from '@/components/ui/switch'
import { Textarea } from '@/components/ui/textarea'
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group'
import {
  COLORES,
  FORMATOS,
  type Ajustes,
  type Formato,
  type PosicionTexto,
  type Suavizado,
} from '@/lib/ajustes'
import { cn } from '@/lib/utils'

type AjustesSinFotos = Omit<Ajustes, 'fotos'>

interface Props {
  ajustes: AjustesSinFotos
  onCambiar: (ajustes: AjustesSinFotos) => void
}

const ICONO_FORMATO: Record<Formato, ReactNode> = {
  vertical: <RectangleVertical />,
  cuadrado: <Square />,
  horizontal: <RectangleHorizontal />,
}

export function PanelAjustes({ ajustes, onCambiar }: Props) {
  const cambiar = (parcial: Partial<AjustesSinFotos>) => onCambiar({ ...ajustes, ...parcial })
  const cambiarTexto = (parcial: Partial<AjustesSinFotos['texto']>) =>
    cambiar({ texto: { ...ajustes.texto, ...parcial } })

  return (
    <aside className="flex min-h-0 flex-col border-l border-border">
      <ScrollArea className="min-h-0 flex-1">
        <div className="flex flex-col gap-6 p-4">
          <Seccion titulo="Formato">
            <ToggleGroup
              variant="outline"
              spacing={0}
              className="w-full"
              value={[ajustes.formato]}
              onValueChange={(v) => v[0] && cambiar({ formato: v[0] as Formato })}
            >
              {FORMATOS.map((f) => (
                <ToggleGroupItem key={f.valor} value={f.valor} className="h-auto flex-1 flex-col gap-1 py-2">
                  {ICONO_FORMATO[f.valor]}
                  <span className="text-xs">{f.nombre}</span>
                  <span className="font-mono text-[10px] text-muted-foreground">{f.detalle}</span>
                </ToggleGroupItem>
              ))}
            </ToggleGroup>
          </Seccion>

          <Separator />

          <Seccion titulo="Movimiento">
            <Deslizador
              etiqueta="Duración por foto"
              valor={ajustes.duracion}
              texto={`${ajustes.duracion.toFixed(1)} s`}
              min={0.8}
              max={4}
              paso={0.1}
              onCambio={(duracion) => cambiar({ duracion })}
            />
            <Deslizador
              etiqueta="Tamaño del recuadro"
              valor={ajustes.escala}
              texto={`${Math.round(ajustes.escala * 100)} %`}
              min={0.15}
              max={0.5}
              paso={0.01}
              onCambio={(escala) => cambiar({ escala })}
            />
            <div className="flex flex-col gap-2">
              <Label>Ritmo</Label>
              <ToggleGroup
                variant="outline"
                spacing={0}
                size="sm"
                className="w-full"
                value={[ajustes.suavizado]}
                onValueChange={(v) => v[0] && cambiar({ suavizado: v[0] as Suavizado })}
              >
                <ToggleGroupItem value="continuo" className="flex-1">Continuo</ToggleGroupItem>
                <ToggleGroupItem value="suave" className="flex-1">Frena en cada foto</ToggleGroupItem>
              </ToggleGroup>
            </div>
            <Button
              variant="secondary"
              size="sm"
              onClick={() => cambiar({ semilla: Math.floor(Math.random() * 1_000_000) })}
            >
              <Shuffle />
              Mezclar posiciones de los recuadros
            </Button>
          </Seccion>

          <Separator />

          <Seccion
            titulo="Marco"
            accion={<Switch checked={ajustes.marco} onCheckedChange={(marco) => cambiar({ marco })} />}
          >
            {ajustes.marco && (
              <>
                <Deslizador
                  etiqueta="Grosor"
                  valor={ajustes.grosorMarco}
                  texto={`${(ajustes.grosorMarco * 100).toFixed(1)} %`}
                  min={0.005}
                  max={0.04}
                  paso={0.0025}
                  onCambio={(grosorMarco) => cambiar({ grosorMarco })}
                />
                <SelectorColor valor={ajustes.colorMarco} onCambio={(colorMarco) => cambiar({ colorMarco })} />
              </>
            )}
          </Seccion>

          <Separator />

          <Seccion titulo="Texto">
            <Textarea
              placeholder={'my 2026\nin pictures'}
              value={ajustes.texto.contenido}
              onChange={(e) => cambiarTexto({ contenido: e.target.value })}
              rows={2}
              className="resize-none"
            />
            {ajustes.texto.contenido.trim() && (
              <>
                <div className="flex flex-col gap-2">
                  <Label>Posición</Label>
                  <ToggleGroup
                    variant="outline"
                    spacing={0}
                    size="sm"
                    className="w-full"
                    value={[ajustes.texto.posicion]}
                    onValueChange={(v) => v[0] && cambiarTexto({ posicion: v[0] as PosicionTexto })}
                  >
                    <ToggleGroupItem value="arriba" className="flex-1" aria-label="Arriba">
                      <AlignVerticalJustifyStart />
                    </ToggleGroupItem>
                    <ToggleGroupItem value="centro" className="flex-1" aria-label="Centro">
                      <AlignVerticalJustifyCenter />
                    </ToggleGroupItem>
                    <ToggleGroupItem value="abajo" className="flex-1" aria-label="Abajo">
                      <AlignVerticalJustifyEnd />
                    </ToggleGroupItem>
                  </ToggleGroup>
                </div>
                <Deslizador
                  etiqueta="Tamaño"
                  valor={ajustes.texto.tamano}
                  texto={`${Math.round(ajustes.texto.tamano * 100)}`}
                  min={0.04}
                  max={0.2}
                  paso={0.005}
                  onCambio={(tamano) => cambiarTexto({ tamano })}
                />
                <SelectorColor
                  valor={ajustes.texto.color}
                  onCambio={(color) => cambiarTexto({ color })}
                />
              </>
            )}
          </Seccion>
        </div>
      </ScrollArea>
    </aside>
  )
}

function Seccion({ titulo, accion, children }: { titulo: string; accion?: ReactNode; children: ReactNode }) {
  return (
    <section className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-medium">{titulo}</h2>
        {accion}
      </div>
      {children}
    </section>
  )
}

interface PropsDeslizador {
  etiqueta: string
  valor: number
  texto: string
  min: number
  max: number
  paso: number
  onCambio: (valor: number) => void
}

function Deslizador({ etiqueta, valor, texto, min, max, paso, onCambio }: PropsDeslizador) {
  return (
    <div className="flex flex-col gap-2.5">
      <div className="flex items-center justify-between">
        <Label>{etiqueta}</Label>
        <span className="font-mono text-xs text-muted-foreground tabular-nums">{texto}</span>
      </div>
      <Slider
        value={[valor]}
        min={min}
        max={max}
        step={paso}
        onValueChange={(v) => onCambio(typeof v === 'number' ? v : v[0])}
      />
    </div>
  )
}

function SelectorColor({ valor, onCambio }: { valor: string; onCambio: (valor: string) => void }) {
  return (
    <div className="flex flex-col gap-2">
      <Label>Color</Label>
      <div className="flex gap-2">
        {COLORES.map((c) => (
          <button
            key={c.valor}
            type="button"
            title={c.nombre}
            aria-label={c.nombre}
            aria-pressed={valor === c.valor}
            onClick={() => onCambio(c.valor)}
            className={cn(
              'size-6 rounded-full ring-1 ring-border ring-offset-2 ring-offset-background transition-shadow',
              c.clase,
              valor === c.valor && 'ring-2 ring-foreground',
            )}
          />
        ))}
      </div>
    </div>
  )
}
