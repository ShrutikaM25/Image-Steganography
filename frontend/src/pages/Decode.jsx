import { useState } from 'react'
import { Link } from 'react-router-dom'
import { steganography } from '../api/client'
import Dropzone from '../components/Dropzone'
import { AlertIcon, CheckIcon, DownloadIcon, UnlockIcon, Spinner } from '../components/Icons'

export default function Decode() {
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  const handleDecode = async (e) => {
    e.preventDefault()
    if (!file) {
      setError('Please select an image file')
      return
    }

    setLoading(true)
    setError('')

    try {
      const response = await steganography.decode(file)
      setResult(response.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Decoding failed')
    } finally {
      setLoading(false)
    }
  }

  const handleDownload = async () => {
    try {
      const response = await steganography.downloadResult(result.id)
      const url = URL.createObjectURL(response.data)
      const a = document.createElement('a')
      a.href = url
      a.download = 'extracted-data.bin'
      a.click()
      URL.revokeObjectURL(url)
    } catch {
      setError('Download failed')
    }
  }

  const reset = () => {
    setResult(null)
    setFile(null)
    setError('')
  }

  return (
    <div className="mx-auto max-w-2xl px-4 py-12">
      <div className="mb-8 flex items-center gap-4 animate-fade-up">
        <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-cyan-500/20 text-cyan-300">
          <UnlockIcon className="h-6 w-6" />
        </span>
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight text-white">Extract data</h1>
          <p className="text-sm text-slate-400">Recover a payload hidden inside an image</p>
        </div>
      </div>

      {!result ? (
        <form onSubmit={handleDecode} className="card animate-fade-up space-y-6">
          {error && (
            <div className="alert-error" role="alert">
              <AlertIcon className="mt-0.5 h-4 w-4 shrink-0" />
              {error}
            </div>
          )}

          <Dropzone
            label="Image with hidden data"
            file={file}
            onFile={setFile}
            accept="image/*"
            preview
            hint="Upload the stego image exactly as it was saved"
          />

          <button type="submit" disabled={loading} className="btn-primary w-full !py-3">
            {loading ? <Spinner className="h-4 w-4" /> : <UnlockIcon className="h-4 w-4" />}
            {loading ? 'Extracting...' : 'Extract data'}
          </button>
        </form>
      ) : (
        <div className="card animate-fade-up text-center">
          <span className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-emerald-500/15 text-emerald-300 ring-8 ring-emerald-500/5">
            <CheckIcon className="h-8 w-8" />
          </span>
          <h2 className="mt-5 text-2xl font-bold text-white">Data extracted</h2>
          <p className="mt-2 text-sm text-slate-400">The hidden payload was recovered successfully.</p>

          {error && (
            <div className="alert-error mt-4 text-left" role="alert">
              <AlertIcon className="mt-0.5 h-4 w-4 shrink-0" />
              {error}
            </div>
          )}

          <div className="mt-6 flex flex-col justify-center gap-3 sm:flex-row">
            <button onClick={handleDownload} className="btn-primary">
              <DownloadIcon className="h-4 w-4" />
              Download data
            </button>
            <button onClick={reset} className="btn-secondary">Extract another</button>
            <Link to="/dashboard" className="btn-secondary">Dashboard</Link>
          </div>
        </div>
      )}
    </div>
  )
}
