import { useEffect, useState } from 'react'
import { ImagePlus } from 'lucide-react'

import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { obtenerApi, type PyApi } from '@/lib/pywebview'

function App() {
  const [api, setApi] = useState<PyApi | null>(null)
  const [version, setVersion] = useState<string | null>(null)
  const [fotos, setFotos] = useState<string[]>([])

  useEffect(() => {
    obtenerApi().then(async (pyApi) => {
      setApi(pyApi)
      if (pyApi) setVersion(await pyApi.version())
    })
  }, [])

  async function elegirFotos() {
    if (!api) return
    setFotos(await api.elegir_fotos())
  }

  return (
    <main className="flex min-h-svh flex-col gap-6 p-8">
      <header className="flex items-baseline justify-between">
        <h1 className="text-2xl font-semibold tracking-tight">Zoom Out Infinito</h1>
        <span className="font-mono text-xs text-muted-foreground">
          {api ? `v${version ?? '…'}` : 'sin conexión con Python'}
        </span>
      </header>

      <Card className="max-w-md">
        <CardHeader>
          <CardTitle>Fotos</CardTitle>
          <CardDescription>Elegí las fotos que van a formar el zoom out.</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          <Button onClick={elegirFotos} disabled={!api}>
            <ImagePlus />
            Elegir fotos
          </Button>
          {fotos.length > 0 && (
            <p className="text-sm text-muted-foreground">{fotos.length} fotos seleccionadas</p>
          )}
        </CardContent>
      </Card>
    </main>
  )
}

export default App
