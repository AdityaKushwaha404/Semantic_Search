"use client"
import React from 'react'
import { SignIn, ClerkProvider } from '@clerk/nextjs'

export default function SignInPage() {
  const clerkProps = { publishableKey: process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY, frontendApi: process.env.NEXT_PUBLIC_CLERK_FRONTEND_API } as any

  return (
    <ClerkProvider {...clerkProps}>
      <div className="min-h-screen flex items-center justify-center">
        <div className="w-full max-w-md p-6">
          <SignIn routing="hash" />
        </div>
      </div>
    </ClerkProvider>
  )
}
