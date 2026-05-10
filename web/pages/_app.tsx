"use client"
import '../styles/globals.css'
import type { AppProps } from 'next/app'
import { ClerkProvider } from '@clerk/nextjs'
import Header from '../app/Header'

export default function App({ Component, pageProps }: AppProps) {
  const clerkProps = { publishableKey: process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY, frontendApi: process.env.NEXT_PUBLIC_CLERK_FRONTEND_API } as any

  return (
    <ClerkProvider {...clerkProps}>
      <Header />
      <Component {...pageProps} />
    </ClerkProvider>
  )
}
