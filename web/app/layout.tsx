import './globals.css'
import Header from './Header'
import Providers from './Providers'

export const metadata = {
  title: 'RAGify',
  description: 'PDF semantic search demo',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <Providers>
          <Header />
          {children}
        </Providers>
      </body>
    </html>
  )
}
