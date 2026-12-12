import type { Formato } from '@/lib/ajustes'

// El ancho es el mayor posible sin pasarse del alto disponible (unidades de contenedor).
export const PROPORCION: Record<Formato, string> = {
  vertical: 'aspect-[9/16] w-[min(100cqw,calc(100cqh*9/16))]',
  cuadrado: 'aspect-square w-[min(100cqw,100cqh)]',
  horizontal: 'aspect-[4/3] w-[min(100cqw,calc(100cqh*4/3))]',
  panoramico: 'aspect-video w-[min(100cqw,calc(100cqh*16/9))]',
}
