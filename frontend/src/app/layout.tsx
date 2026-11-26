import type { Metadata } from 'next'
import { ThemeScript } from 'virgo'
import type { ReactNode } from 'react'
import { AppFrame } from '@/core/components/AppFrame'
import { Providers } from '@/core/providers/Providers'
import './globals.css'

export const metadata: Metadata = { title: 'Sagitarius', description: 'Registro de entrenamiento y progreso' }

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="es" suppressHydrationWarning>
      <head>
        <ThemeScript />
      </head>
      <body>
        <Providers>
          <AppFrame>{children}</AppFrame>
        </Providers>
      </body>
    </html>
  )
}
