import React, { useState, useEffect } from 'react'

// SemanticSearchApp — single-file React component styled with Tailwind CSS
// Mock state: uploaded file, processing steps, search results

export default function App() {
  const [uploadedFile, setUploadedFile] = useState(null)
  const [isProcessing, setIsProcessing] = useState(false)
  const [processingStep, setProcessingStep] = useState(0)
  const processingSteps = [
    'Extracting content...',
    'Generating embeddings...',
    'Optimizing for retrieval...',
  ]

  const [query, setQuery] = useState('')
  const [results, setResults] = useState([])
  const [searchError, setSearchError] = useState('')
  const [apiBase] = useState(process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000')
  const [mode, setMode] = useState('Semantic')
  const [progress, setProgress] = useState(0)
  const [indexedSource, setIndexedSource] = useState('')

  // Helper: highlight matching terms (simple, safe-ish)
  const highlight = (text, q) => {
    if (!q) return escapeHtml(text)
    const safeQ = q.trim().replace(/[.*+?^${}()|[\\]\\]/g, '')
    if (!safeQ) return escapeHtml(text)
    try {
      const re = new RegExp(`(${safeQ.split(/\\s+/).join('|')})`, 'ig')
      return escapeHtml(text).replace(re, (m) => `<mark class="bg-yellow-200 rounded px-1">${m}</mark>`)
    } catch (e) {
      return escapeHtml(text)
    }
  }

  function escapeHtml(unsafe) {
    return String(unsafe)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;')
  }

  const [indexed, setIndexed] = useState(false)

  const doSearch = () => {
    const q = query.trim()
    if (!q) return setResults([])
    if (!indexedSource) {
      setSearchError('Please upload and index a PDF before searching.')
      setResults([])
      return
    }

    setSearchError('')
    setResults([])
    fetch(`${apiBase}/search`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: q, mode, top_k: 5, source: indexedSource }),
    })
      .then((r) => r.json())
      .then((data) => {
        if (data.error) {
          setSearchError(data.error)
          setResults([])
          return
        }

        const docs = (data.documents && data.documents[0]) || []
        const dists = (data.distances && data.distances[0]) || []
        const metas = (data.metadatas && data.metadatas[0]) || []
        const sims = (data.similarities && data.similarities[0]) || docs.map((_, i) => 1 - (dists[i] || 0))

        const out = docs.map((text, i) => ({
          id: `${i}`,
          text,
          score: sims[i] ?? (1 - (dists[i] || 0)),
          meta: metas[i] || {},
        }))
        setResults(out)
      })
      .catch((e) => {
        console.error('search error', e)
        setSearchError('Search request failed. Check backend connection.')
        setResults([])
      })
  }

  // Drag & drop handlers
  const onDrop = (e) => {
    e.preventDefault()
    const f = e.dataTransfer.files && e.dataTransfer.files[0]
    if (f) setUploadedFile(f)
  }
  const onFileChange = (e) => {
    const f = e.target.files && e.target.files[0]
    if (f) {
      setUploadedFile(f)
      setIndexed(false)
      setIndexedSource('')
      setResults([])
      setSearchError('')
      setProgress(0)
      setProcessingStep(0)
    }
  }

  const uploadFileToServer = async (file) => {
    if (!file) return null
    const fd = new FormData()
    fd.append('file', file, file.name)
    try {
      setIsProcessing(true)
      setProgress(5)
      const res = await fetch(`${apiBase}/upload`, { method: 'POST', body: fd })
      const data = await res.json()
      setProgress(100)
      setIsProcessing(false)
      if (data && data.status === 'ok') {
        setIndexed(true)
        setIndexedSource(file.name)
        return data
      }
      setSearchError((data && data.detail) || 'Indexing failed')
      return data
    } catch (e) {
      setIsProcessing(false)
      console.error('upload error', e)
      setSearchError('Upload/indexing failed. Check backend connection.')
      return null
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 py-16 px-6 flex justify-center">
      <div className="w-full max-w-[900px]">
        <div className="space-y-12">
          {/* HERO */}
          <header className="text-center">
            <div className="inline-block px-3 py-1 rounded-2xl bg-white shadow-sm">
              <span className="text-sm font-medium text-gray-700">SemantiQ</span>
            </div>
            <h1 className="mt-8 text-3xl md:text-4xl font-extrabold text-gray-900 leading-tight">
              Search your PDFs with Semantic Understanding
            </h1>
            <p className="mt-4 text-gray-600 max-w-2xl mx-auto">
              Find information based on meaning, not just keywords. Upload documents, index them, and retrieve
              context-aware results instantly.
            </p>
            <p className="mt-2 text-sm text-gray-500">Built for developers, students, and organizations working with large-scale knowledge.</p>

            <div className="mt-6">
              {/* Hero contains only heading and subheading per design */}
            </div>
          </header>

          {/* Semantic Search Workspace */}
          <section className="bg-white rounded-2xl shadow-md p-8 space-y-6">
            <h2 className="text-lg font-semibold text-gray-800 text-center">Semantic Search Workspace</h2>

            {/* Upload Area (centered, vertical) */}
            <div
              onDragOver={(e) => e.preventDefault()}
              onDrop={onDrop}
              className="mx-auto max-w-[640px] w-full rounded-xl border-2 border-dashed border-gray-200 p-6 text-center bg-gray-50"
            >
              <p className="text-sm text-gray-600">Upload your PDF to begin indexing</p>
              <div className="mt-4 flex justify-center items-center gap-3">
                <label className="px-4 py-2 rounded-lg bg-white border shadow-sm cursor-pointer text-sm text-gray-700">
                  <input type="file" accept="application/pdf" onChange={onFileChange} className="hidden" />
                  Upload Document
                </label>
                <button
                  onClick={async () => {
                    if (!uploadedFile) return
                    // upload file to backend which will ingest and index
                    await uploadFileToServer(uploadedFile)
                  }}
                  disabled={!uploadedFile || isProcessing}
                  className="px-4 py-2 rounded-lg bg-indigo-600 text-white shadow-sm disabled:opacity-50 disabled:cursor-not-allowed text-sm"
                >
                  {isProcessing ? 'Indexing...' : 'Index Document'}
                </button>
              </div>
              <div className="mt-4 text-sm text-gray-500">
                {uploadedFile ? (
                  <div className="inline-flex items-center gap-3 px-3 py-2 bg-white rounded-lg shadow-sm">
                    <svg className="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V7" />
                    </svg>
                    <div>
                      <div className="text-sm font-medium text-gray-800">{uploadedFile.name}</div>
                      <div className="text-xs text-gray-500">{indexed ? `Indexed — ready for search (${indexedSource})` : 'PDF ready for indexing'}</div>
                    </div>
                  </div>
                ) : (
                  <div className="text-gray-400">No file selected</div>
                )}
              </div>
            </div>

            {/* Processing Status */}
            <div className="max-w-[640px] mx-auto w-full space-y-3">
              {isProcessing || progress > 0 ? (
                <div className="p-4 rounded-lg bg-gray-50 border border-gray-100">
                  <div className="flex items-center justify-between">
                    <div className="text-sm text-gray-700 font-medium">Processing</div>
                    <div className="text-xs text-gray-500">{progress}%</div>
                  </div>
                  <div className="mt-3 space-y-2">
                    {processingSteps.map((s, i) => (
                      <div key={s} className="flex items-center gap-3 text-sm text-gray-600">
                        <div className="w-4 h-4">
                          {i === processingStep && isProcessing ? (
                            <svg className="w-4 h-4 animate-spin text-gray-500" viewBox="0 0 24 24">
                              <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="3" strokeDasharray="31.4" strokeLinecap="round" fill="none" />
                            </svg>
                          ) : (
                            <div className={`w-3 h-3 rounded-full ${i < processingStep || (!isProcessing && progress===100 && i<=processingStep) ? 'bg-emerald-400' : 'bg-gray-300'}`}></div>
                          )}
                        </div>
                        <div>{s}</div>
                      </div>
                    ))}
                  </div>
                </div>
              ) : null}
            </div>

            {/* Search Input */}
            <div className="max-w-[640px] mx-auto w-full">
              <div className="flex flex-col gap-3">
                <input
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  className="w-full rounded-xl border border-gray-200 p-4 shadow-sm"
                  placeholder="Search across your document using natural language..."
                />
                <div className="flex items-center justify-between gap-4">
                  <div className="flex items-center gap-3">
                    <select value={mode} onChange={(e) => setMode(e.target.value)} className="rounded-lg border p-2 text-sm">
                      <option>Semantic</option>
                      <option>Keyword</option>
                    </select>
                    <button onClick={doSearch} className="px-4 py-2 rounded-2xl bg-emerald-600 text-white shadow-md">Search</button>
                  </div>
                  <div className="text-sm text-gray-500">Mode: {mode}</div>
                </div>
              </div>
            </div>

            {/* Results Section */}
            <div className="max-w-[640px] mx-auto w-full space-y-4">
              <h3 className="text-sm font-semibold text-gray-700">Top Results</h3>

              {searchError ? (
                <div className="text-sm text-red-600">{searchError}</div>
              ) : results.length === 0 ? (
                <div className="text-gray-400">No results yet — try a query or upload a document</div>
              ) : (
                <div className="space-y-4">
                  {results.map((r) => (
                    <article key={r.id} className="p-4 bg-white rounded-2xl shadow-md border">
                      <div className="flex flex-col gap-3">
                        <p className="text-sm text-gray-700 max-h-16 overflow-hidden" dangerouslySetInnerHTML={{ __html: highlight(r.text, query) }} />

                        <div className="flex items-center justify-between text-xs text-gray-500">
                          <div className="flex items-center gap-4">
                            <div>Relevance Score: {(r.score ?? 0).toFixed(2)}</div>
                            <div>Chunk: {r.meta?.chunk_index ?? '-'}</div>
                          </div>
                          <div className="text-right text-xs text-gray-400">Source: {r.meta?.source_name || r.meta?.source || '-'}</div>
                        </div>
                      </div>
                    </article>
                  ))}
                </div>
              )}
            </div>
          </section>

          {/* Key Value Explanation */}
          <section className="bg-white rounded-2xl shadow-md p-8 space-y-6">
            <h3 className="text-lg font-semibold text-gray-800 text-center">Keyword Search vs Semantic Search</h3>

            <div className="space-y-6">
              <div className="p-4 rounded-xl border bg-gray-50">
                <div className="text-sm font-medium text-gray-700">Query: "How to improve application performance?"</div>
                <div className="mt-2 text-sm text-gray-600">Keyword Search: Fails due to wording mismatch</div>
                <div className="mt-2 text-sm text-gray-600">Semantic Search: Finds:</div>
                <ul className="mt-2 list-disc list-inside text-sm text-gray-600">
                  <li>Optimizing rendering speed</li>
                  <li>Reducing latency in execution</li>
                </ul>
                <div className="mt-2 text-sm text-gray-500 italic">Understands intent, not exact phrasing</div>
              </div>

              <div className="p-4 rounded-xl border bg-gray-50">
                <div className="text-sm font-medium text-gray-700">Query: "Handling errors in APIs"</div>
                <div className="mt-2 text-sm text-gray-600">Keyword Search: Limited to exact phrase matches</div>
                <div className="mt-2 text-sm text-gray-600">Semantic Search: Finds:</div>
                <ul className="mt-2 list-disc list-inside text-sm text-gray-600">
                  <li>Exception handling</li>
                  <li>Failure response strategies</li>
                  <li>Error management patterns</li>
                </ul>
              </div>
            </div>
          </section>

          {/* How It Works */}
          <section className="bg-white rounded-2xl shadow-md p-8 space-y-4">
            <h3 className="text-lg font-semibold text-gray-800 text-center">How It Works</h3>
            <ol className="space-y-3 text-sm text-gray-600">
              <li>
                <strong>Upload Document:</strong> Provide a PDF to start the pipeline.
              </li>
              <li>
                <strong>Content Extraction:</strong> Convert PDF pages into raw text and layout.
              </li>
              <li>
                <strong>Smart Chunking:</strong> Break document into retrieval-friendly passages.
              </li>
              <li>
                <strong>Embedding Generation:</strong> Map chunks to semantic vectors.
              </li>
              <li>
                <strong>Vector Storage:</strong> Store vectors for efficient nearest-neighbor search.
              </li>
              <li>
                <strong>Contextual Retrieval:</strong> Return the most relevant chunks for a query.
              </li>
            </ol>
          </section>

          {/* Design Decisions */}
          <section className="bg-white rounded-2xl shadow-md p-8 space-y-3">
            <h3 className="text-lg font-semibold text-gray-800 text-center">Why This Approach Works</h3>
            <ul className="list-disc list-inside text-sm text-gray-600">
              <li>Handles language variation effectively</li>
              <li>Delivers higher relevance than keyword search</li>
              <li>Scales to large document systems</li>
              <li>Enables intelligent information retrieval</li>
            </ul>
          </section>

          {/* Footer */}
          <footer className="text-center text-sm text-gray-500 py-6">
            <div className="font-medium">SemantiQ</div>
            <div>Built by Aditya Kushwaha — Hackathon Submission</div>
          </footer>
        </div>
      </div>
    </div>
  )
}
