import { useEffect, useMemo, useRef, useState } from 'react'
import { Video } from 'lucide-react'

import { BarraExportar } from '@/components/barra-exportar'
import { EditorRecuadros } from '@/components/editor-recuadros'
import { ListaFotos, type Foto } from '@/components/lista-fotos'
import { PanelAjustes } from '@/components/panel-ajustes'
import { VistaPrevia, type Modo } from '@/components/vista-previa'
import { AJUSTES_INICIALES, type Ajustes, type Posicion } from '@/lib/ajustes'
import { base64AUrlVideo, obtenerApi, type EstadoExportacion, type PyApi } from '@/lib/pywebview'

const ESPERA_VISTA_PREVIA_MS = 450
const INTERVALO_PROGRESO_MS = 250

function App() {
  const [api, setApi] = useState<PyApi | null>(null)
  const [conectado, setConectado] = useState<boolean | null>(null)
  const [fotos, setFotos] = useState<Foto[]>([])
  const [cargandoFotos, setCargandoFotos] = useState(false)
  const [ajustes, setAjustes] = useState(AJUSTES_INICIALES)
  const [previa, setPrevia] = useState<{ url: string | null; cargando: boolean; error: string | null }>(
    { url: null, cargando: false, error: null },
  )
  const [exportacion, setExportacion] = useState<EstadoExportacion>({ estado: 'inactivo' })
  const [modo, setModo] = useState<Modo>('previa')
  const [seleccion, setSeleccion] = useState(1) // foto cuyo recuadro se acomoda (1..n-1)
  const pedidoPrevia = useRef(0)

  const ajustesCompletos: Ajustes = useMemo(
    () => ({ ...ajustes, fotos: fotos.map((f) => f.ruta), recuadros: fotos.map((f) => f.recuadro) }),
    [ajustes, fotos],
  )
  const indiceEditor = Math.min(Math.max(seleccion, 1), Math.max(fotos.length - 1, 1))

  function fijarRecuadro(indice: number, posicion: Posicion | null) {
    setFotos((actuales) => actuales.map((f, i) => (i === indice ? { ...f, recuadro: posicion } : f)))
  }

  function seleccionarFoto(indice: number) {
    setModo('recuadros')
    // La primera foto no contiene ningún recuadro: se muestra la segunda, que la contiene a ella
    setSeleccion(Math.max(indice, 1))
  }

  useEffect(() => {
    obtenerApi().then((pyApi) => {
      setApi(pyApi)
      setConectado(pyApi !== null)
    })
  }, [])

  // Vista previa: se regenera sola un rato después del último cambio.
  useEffect(() => {
    if (!api || ajustesCompletos.fotos.length < 2) return
    const id = ++pedidoPrevia.current
    const temporizador = setTimeout(async () => {
      setPrevia((p) => ({ ...p, cargando: true, error: null }))
      const resultado = await api.previsualizar(ajustesCompletos)
      if (id !== pedidoPrevia.current || resultado === null) return // llegó un pedido más nuevo
      setPrevia((anterior) => {
        if (anterior.url) URL.revokeObjectURL(anterior.url)
        return resultado.video
          ? { url: base64AUrlVideo(resultado.video), cargando: false, error: null }
          : { url: null, cargando: false, error: resultado.error ?? 'No se pudo generar la vista previa.' }
      })
    }, ESPERA_VISTA_PREVIA_MS)
    return () => clearTimeout(temporizador)
  }, [api, ajustesCompletos])

  // Con menos de 2 fotos no hay vista previa.
  useEffect(() => {
    if (fotos.length >= 2) return
    pedidoPrevia.current++
    setPrevia((anterior) => {
      if (anterior.url) URL.revokeObjectURL(anterior.url)
      return { url: null, cargando: false, error: null }
    })
  }, [fotos.length])

  // Progreso de la exportación.
  useEffect(() => {
    if (!api || exportacion.estado !== 'exportando') return
    const intervalo = setInterval(async () => setExportacion(await api.estado_exportacion()),
      INTERVALO_PROGRESO_MS)
    return () => clearInterval(intervalo)
  }, [api, exportacion.estado])

  async function agregarFotos() {
    if (!api) return
    setCargandoFotos(true)
    try {
      const nuevas = await api.elegir_fotos()
      setFotos((actuales) => [...actuales, ...nuevas.map((f) => ({ ...f, id: crypto.randomUUID(), recuadro: null }))])
    } finally {
      setCargandoFotos(false)
    }
  }

  async function exportar() {
    if (!api) return
    const resultado = await api.exportar(ajustesCompletos)
    if (resultado.iniciado) {
      setExportacion({ estado: 'exportando', hecho: 0, total: 0, ruta: resultado.ruta })
    } else if (resultado.error) {
      setExportacion({ estado: 'error', error: resultado.error })
    }
  }

  return (
    <div className="grid h-svh grid-rows-[auto_1fr]">
      <header className="flex h-14 items-center justify-between gap-4 border-b border-border px-4">
        <div className="flex items-center gap-3">
          <h1 className="flex items-center gap-2 text-base font-semibold tracking-tight">
            <span className="flex size-7 items-center justify-center rounded-md bg-card ring-1 ring-border">
              <Video className="size-4" />
            </span>
            Zoom Out Infinito
          </h1>
          {conectado === false && (
            <span className="text-xs text-destructive">Sin conexión con Python</span>
          )}
        </div>
        <BarraExportar
          estado={exportacion}
          puedeExportar={!!api && fotos.length >= 2}
          onExportar={exportar}
          onCancelar={() => api?.cancelar_exportacion()}
          onMostrar={(ruta) => api?.mostrar_en_carpeta(ruta)}
        />
      </header>

      <main className="grid min-h-0 grid-cols-[16rem_1fr_18rem]">
        <ListaFotos
          fotos={fotos}
          onCambiar={setFotos}
          onAgregar={agregarFotos}
          cargando={cargandoFotos}
          deshabilitado={!api}
          seleccionada={modo === 'recuadros' && fotos.length >= 2 ? indiceEditor : null}
          onSeleccionar={seleccionarFoto}
        />
        <VistaPrevia
          modo={modo}
          onModo={setModo}
          editor={
            <EditorRecuadros
              api={api}
              ajustes={ajustesCompletos}
              indice={indiceEditor}
              onCambiarIndice={setSeleccion}
              onFijar={fijarRecuadro}
            />
          }
          formato={ajustes.formato}
          url={previa.url}
          cargando={previa.cargando}
          error={previa.error}
          cantidadFotos={fotos.length}
        />
        <PanelAjustes ajustes={ajustes} onCambiar={setAjustes} />
      </main>
    </div>
  )
}

export default App
