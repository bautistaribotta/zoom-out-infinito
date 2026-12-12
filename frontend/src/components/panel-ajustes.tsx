import type { ReactNode } from 'react'
import {
  AlignVerticalJustifyCenter,
  AlignVerticalJustifyEnd,
  AlignVerticalJustifyStart,
  Monitor,
  RectangleHorizontal,
  RectangleVertical,
  Shuffle,
  Square,
} from 'lucide-react'

import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Separator } from '@/components/ui/separator'
import { Slider } from '@/components/ui/slider'
import { Switch } from '@/components/ui/switch'
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group'
import {
  COLORES,
  FORMATOS,
  type AjustesSinFotos,
  type Formato,
  type Fuente,
  type PosicionTexto,
  type Suavizado,
} from '@/lib/ajustes'
import { cn } from '@/lib/utils'

interface Props {
  ajustes: AjustesSinFotos
  onCambiar: (ajustes: AjustesSinFotos) => void
}

const ICONO_FORMATO: Record<Formato, ReactNode> = {
  vertical: <RectangleVertical />,
  cuadrado: <Square />,
  horizontal: <RectangleHorizontal />,
  panoramico: <Monitor />,
}

export function PanelAjustes({ ajustes, onCambiar }: Props) {
  const cambiar = (parcial: Partial<AjustesSinFotos>) => onCambiar({ ...ajustes, ...parcial })
  const cambiarTexto = (parcial: Partial<AjustesSinFotos['texto']>) =>
    cambiar({ texto: { ...ajustes.texto, ...parcial } })
  const hayTexto = Boolean(ajustes.texto.izquierda.trim() || ajustes.texto.derecha.trim())

  return (
    <aside className="flex min-h-0 flex-col border-l border-border">
      <ScrollArea className="min-h-0 flex-1">
        <div className="flex flex-col gap-6 p-4">
          <Seccion titulo="Formato">
            <ToggleGroup
              variant="outline"
              spacing={0}
              className="grid w-full grid-cols-4"
              value={[ajustes.formato]}
              onValueChange={(v) => v[0] && cambiar({ formato: v[0] as Formato })}
            >
              {FORMATOS.map((f) => (
                <ToggleGroupItem key={f.valor} value={f.valor} className="h-auto flex-col gap-1 px-1 py-2">
                  {ICONO_FORMATO[f.valor]}
                  <span className="text-[11px]">{f.nombre}</span>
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
              texto={`${ajustes.duracion.toFixed(2)} s`}
              min={0.6}
              max={4}
              paso={0.01}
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
                <ToggleGroupItem value="suave" className="flex-1">Frena en cada foto</ToggleGroupItem>
                <ToggleGroupItem value="continuo" className="flex-1">Continuo</ToggleGroupItem>
              </ToggleGroup>
            </div>
            <label className="flex items-center justify-between gap-3">
              <span className="flex flex-col gap-0.5">
                <span className="text-sm font-medium">Cuadro a cuadro</span>
                <span className="text-xs text-muted-foreground">Avanza a saltos, como stop-motion</span>
              </span>
              <Switch
                checked={ajustes.cuadroACuadro}
                onCheckedChange={(cuadroACuadro) => cambiar({ cuadroACuadro })}
              />
            </label>
            <label className="flex items-center justify-between gap-3">
              <span className="flex flex-col gap-0.5">
                <span className="text-sm font-medium">Evitar caras</span>
                <span className="text-xs text-muted-foreground">Los recuadros no tapan a nadie</span>
              </span>
              <Switch
                checked={ajustes.evitarCaras}
                onCheckedChange={(evitarCaras) => cambiar({ evitarCaras })}
              />
            </label>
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

          <Seccion titulo="Texto">
            <div className="grid grid-cols-2 gap-2">
              <div className="flex flex-col gap-1.5">
                <Label htmlFor="texto-izquierda" className="text-xs text-muted-foreground">Izquierda</Label>
                <Input
                  id="texto-izquierda"
                  placeholder="my 2026"
                  value={ajustes.texto.izquierda}
                  onChange={(e) => cambiarTexto({ izquierda: e.target.value })}
                />
              </div>
              <div className="flex flex-col gap-1.5">
                <Label htmlFor="texto-derecha" className="text-xs text-muted-foreground">Derecha</Label>
                <Input
                  id="texto-derecha"
                  placeholder="in pictures"
                  value={ajustes.texto.derecha}
                  onChange={(e) => cambiarTexto({ derecha: e.target.value })}
                />
              </div>
            </div>
            {hayTexto && (
              <>
                <div className="grid grid-cols-2 gap-2">
                  <div className="flex flex-col gap-2">
                    <Label>Altura</Label>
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
                  <div className="flex flex-col gap-2">
                    <Label>Tipografía</Label>
                    <ToggleGroup
                      variant="outline"
                      spacing={0}
                      size="sm"
                      className="w-full"
                      value={[ajustes.texto.fuente]}
                      onValueChange={(v) => v[0] && cambiarTexto({ fuente: v[0] as Fuente })}
                    >
                      <ToggleGroupItem value="inter" className="flex-1">Inter</ToggleGroupItem>
                      <ToggleGroupItem value="geist" className="flex-1">Geist</ToggleGroupItem>
                    </ToggleGroup>
                  </div>
                </div>
                <Deslizador
                  etiqueta="Tamaño"
                  valor={ajustes.texto.tamano}
                  texto={`${(ajustes.texto.tamano * 100).toFixed(1)}`}
                  min={0.03}
                  max={0.12}
                  paso={0.002}
                  onCambio={(tamano) => cambiarTexto({ tamano })}
                />
                <SelectorColor valor={ajustes.texto.color} onCambio={(color) => cambiarTexto({ color })} />
              </>
            )}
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
