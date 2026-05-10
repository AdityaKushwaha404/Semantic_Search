"use client"
import React, { useEffect, useState } from 'react'
import { SignedIn, SignedOut, SignInButton, SignUpButton, UserButton } from '@clerk/nextjs'
import { FiMoon, FiSun } from 'react-icons/fi'

export default function Header() {
  const [dark, setDark] = useState(false)

  // initialize theme from localStorage (default light)
  useEffect(() => {
    try {
      const stored = localStorage.getItem('theme')
      const shouldDark = stored ? stored === 'dark' : false
      setDark(shouldDark)
      if (typeof document !== 'undefined') document.documentElement.classList.toggle('dark', shouldDark)
    } catch (e) {
      // ignore
    }
  }, [])

  useEffect(() => {
    try {
      localStorage.setItem('theme', dark ? 'dark' : 'light')
      if (typeof document !== 'undefined') document.documentElement.classList.toggle('dark', dark)
    } catch (e) {
      // ignore
    }
  }, [dark])

  return (
    <header className="border-b">
      <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="h-8 w-8 bg-indigo-600 text-white rounded flex items-center justify-center font-bold">R</div>
          <div className="text-lg font-semibold">RAGify</div>
        </div>
        <nav className="flex items-center gap-3">
          <button
            aria-label="Toggle dark mode"
            onClick={() => setDark((s) => !s)}
            className="p-2 rounded-md hover:bg-gray-100 dark:hover:bg-neutral-800"
          >
            {dark ? <FiMoon className="w-5 h-5" /> : <FiSun className="w-5 h-5" />}
          </button>

          <SignedOut>
            <SignInButton>
              <button className="px-3 py-1 rounded border">Sign in</button>
            </SignInButton>
            <SignUpButton>
              <button className="px-3 py-1 rounded bg-indigo-600 text-white">Sign up</button>
            </SignUpButton>
          </SignedOut>
          <SignedIn>
            <UserButton />
          </SignedIn>
        </nav>
      </div>
    </header>
  )
}
