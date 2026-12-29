import { useState } from 'react'
import { Link } from 'react-router-dom'
import { steganography } from '../api/client'
import Dropzone from '../components/Dropzone'
import { AlertIcon, CheckIcon, DownloadIcon, LockIcon, Spinner } from '../components/Icons'

export default function Encode() {
  const [carrier, setCarrier] = useState(null)
  const [secret, setSecret] = useState(null)
  const [algorithm, setAlgorithm] = useState('lsb')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  const handleEncode = async (e) => {
    e.preventDefault()
    if (!carrier || !secret) {
      setError('Please select both a carrier image and a secret file')
      return
    }

    setLoading(true)
    setError('')

    try {
      const response = await steganography.encode(carrier, secret, algorithm)
      setResult(response.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Encoding failed')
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
      a.download = 'stego-image.png'
      a.click()
      URL.revokeObjectURL(url)
    } catch {
      setError('Download failed')
    }
  }

  const reset = () => {
    setResult(null)
    setCarrier(null)
    setSecret(null)
    setError('')
  }

  return (
    <div className="mx-auto max-w-2xl px-4 py-12">
      <div className="mb-8 flex items-center gap-4 animate-fade-up">
        <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-indigo-500/20 text-indigo-300">
          <LockIcon className="h-6 w-6" />
        </span>
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight text-white">Hide data</h1>
          <p className="text-sm text-slate-400">Embed a secret inside a carrier image</p>
        </div>
      </div>

      {!result ? (
        <form onSubmit={handleEncode} className="card animate-fade-up space-y-6">
          {error && (
            <div className="alert-error" role="alert">
              <AlertIcon className="mt-0.5 h-4 w-4 shrink-0" />
              {error}
            </div>
          )}

          <div className="space-y-1">
            <span className="flex items-center gap-2 text-xs font-semibold uppercase tracking-widest text-indigo-300">
              <span className="flex h-5 w-5 items-center justify-center rounded-full bg-indigo-500/20 text-[10px]">1</span>
              Carrier
            </span>
            <Dropzone
              file={carrier}
              onFile={setCarrier}
              accept="image/*"
              preview
              hint="PNG recommended. JPG compression can destroy hidden data."
            />
          </div>

          <div className="space-y-1">
            <span className="flex items-center gap-2 text-xs font-semibold uppercase tracking-widest text-indigo-300">
              <span className="flex h-5 w-5 items-center justify-center rounded-full bg-indigo-500/20 text-[10px]">2</span>
              Secret
            </span>
            <Dropzone file={secret} onFile={setSecret} hint="Any file or text document to hide" />
          </div>

          <div className="space-y-1">
            <span className="flex items-center gap-2 text-xs font-semibold uppercase tracking-widest text-indigo-300">
              <span className="flex h-5 w-5 items-center justify-center rounded-full bg-indigo-500/20 text-[10px]">3</span>
              Algorithm
            </span>
            <select
              value={algorithm}
              onChange={(e) => setAlgorithm(e.target.value)}
              className="input-field"
              aria-label="Algorithm"
            >
              <option value="lsb">LSB (Least Significant Bit)</option>
              <option value="dct">DCT (Discrete Cosine Transform)</option>
            </select>
          </div>

          <button type="submit" disabled={loading} className="btn-primary w-full !py-3">
            {loading ? <Spinner className="h-4 w-4" /> : <LockIcon className="h-4 w-4" />}
            {loading ? 'Encoding...' : 'Hide data'}
          </button>
        </form>
      ) : (
        <div className="card animate-fade-up text-center">
          <span className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-emerald-500/15 text-emerald-300 ring-8 ring-emerald-500/5">
            <CheckIcon className="h-8 w-8" />
          </span>
          <h2 className="mt-5 text-2xl font-bold text-white">Data hidden successfully</h2>
          <p className="mt-2 text-sm text-slate-400">Your stego image is ready to download.</p>

          {error && (
            <div className="alert-error mt-4 text-left" role="alert">
              <AlertIcon className="mt-0.5 h-4 w-4 shrink-0" />
              {error}
            </div>
          )}

          <div className="mt-6 flex flex-col justify-center gap-3 sm:flex-row">
            <button onClick={handleDownload} className="btn-primary">
              <DownloadIcon className="h-4 w-4" />
              Download image
            </button>
            <button onClick={reset} className="btn-secondary">Hide another</button>
            <Link to="/dashboard" className="btn-secondary">Dashboard</Link>
          </div>
        </div>
      )}
    </div>
  )
}
