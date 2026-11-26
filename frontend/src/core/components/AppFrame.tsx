'use client'

import { Dumbbell, Home, LineChart, ListChecks } from 'lucide-react'
import { AppShell, ThemeToggle, type AppShellNavItem } from 'virgo'
import type { ReactNode } from 'react'

const NAV_ITEMS: readonly AppShellNavItem[] = [
  { href: '/', label: 'Hoy', icon: Home },
  { href: '/rutinas', label: 'Rutinas', icon: ListChecks },
  { href: '/ejercicios', label: 'Ejercicios', icon: Dumbbell },
  { href: '/progreso', label: 'Progreso', icon: LineChart },
]

export function AppFrame({ children }: { children: ReactNode }) {
  return (
    <AppShell navItems={NAV_ITEMS} brand="Sagitarius" sidebarFooter={<ThemeToggle />}>
      <div className="flex justify-end px-4 pt-3 md:hidden">
        <ThemeToggle />
      </div>
      <div className="mx-auto flex max-w-3xl flex-col gap-5 p-4 pb-24 md:p-8">{children}</div>
    </AppShell>
  )
}
