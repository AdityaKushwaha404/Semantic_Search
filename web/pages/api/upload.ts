import type { NextApiRequest, NextApiResponse } from 'next'

export const config = {
  api: { bodyParser: false },
}

const BACKEND = process.env.BACKEND_URL || 'http://localhost:8000'

export default async function handler(req: NextApiRequest, res: NextApiResponse) {
  if (req.method !== 'POST') return res.status(405).json({ error: 'Method not allowed' })

  try {
    const backendRes = await fetch(`${BACKEND}/upload`, {
      method: 'POST',
      headers: req.headers as any,
      // Forward the raw request stream
      body: req as any,
    })

    const data = await backendRes.json().catch(() => ({}))
    res.status(backendRes.status).json(data)
  } catch (err: any) {
    res.status(500).json({ error: err.message || 'Proxy upload failed' })
  }
}
