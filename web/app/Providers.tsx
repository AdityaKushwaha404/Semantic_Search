"use client"
import React from 'react'
import { ClerkProvider } from '@clerk/nextjs'

export default function Providers({ children }: { children: React.ReactNode }) {
  const clerkProps = { publishableKey: process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY, frontendApi: process.env.NEXT_PUBLIC_CLERK_FRONTEND_API } as any

  return (
    <ClerkProvider {...clerkProps}>
      {children}
    </ClerkProvider>
  )
}
