import { useState } from 'react'
import { steganography } from '../api/client'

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

  return (
    <div className="min-h-screen bg-gray-50 py-12 px-4">
      <div className="max-w-2xl mx-auto">
        <h1 className="text-4xl font-bold mb-8 text-gray-800">Extract Hidden Data</h1>

        {!result ? (
          <form onSubmit={handleDecode} className="card space-y-6">
            {error && <div className="bg-red-100 text-red-700 p-4 rounded">{error}</div>}

            <div>
              <label className="block text-gray-700 font-medium mb-2">Image with Hidden Data</label>
              <input
                type="file"
                accept="image/*"
                onChange={(e) => setFile(e.target.files[0])}
                className="input-field"
                required
              />
              <p className="text-gray-500 text-sm mt-1">Upload the image containing secret data</p>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="btn-primary w-full disabled:opacity-50"
            >
              {loading ? 'Extracting...' : 'Extract Data'}
            </button>
          </form>
        ) : (
          <div className="card text-center">
            <div className="text-5xl mb-4">✅</div>
            <h2 className="text-2xl font-bold mb-4 text-gray-800">Data Extracted!</h2>
            <p className="text-gray-600 mb-6">Your hidden data has been successfully extracted</p>
            <button
              onClick={() => {
                setResult(null)
                setFile(null)
              }}
              className="btn-primary"
            >
              Extract Another
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
