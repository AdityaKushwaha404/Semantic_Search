"use client"
import dynamic from 'next/dynamic'

// Load the App component client-side to avoid SSR differences
const App = dynamic(() => import('../components/App'), { ssr: false })

export default function HomePage() {
  return <App />
}
