import { useState } from 'react'
import { steganography } from '../api/client'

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
      setError('Please select both carrier and secret files')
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

  return (
    <div className="min-h-screen bg-gray-50 py-12 px-4">
      <div className="max-w-2xl mx-auto">
        <h1 className="text-4xl font-bold mb-8 text-gray-800">Hide Data in Image</h1>

        {!result ? (
          <form onSubmit={handleEncode} className="card space-y-6">
            {error && <div className="bg-red-100 text-red-700 p-4 rounded">{error}</div>}

            <div>
              <label className="block text-gray-700 font-medium mb-2">Carrier Image</label>
              <input
                type="file"
                accept="image/*"
                onChange={(e) => setCarrier(e.target.files[0])}
                className="input-field"
                required
              />
              <p className="text-gray-500 text-sm mt-1">The image that will contain your secret</p>
            </div>

            <div>
              <label className="block text-gray-700 font-medium mb-2">Secret Data</label>
              <input
                type="file"
                onChange={(e) => setSecret(e.target.files[0])}
                className="input-field"
                required
              />
              <p className="text-gray-500 text-sm mt-1">File or text to hide</p>
            </div>

            <div>
              <label className="block text-gray-700 font-medium mb-2">Algorithm</label>
              <select
                value={algorithm}
                onChange={(e) => setAlgorithm(e.target.value)}
                className="input-field"
              >
                <option value="lsb">LSB (Least Significant Bit)</option>
                <option value="dct">DCT (Discrete Cosine Transform)</option>
              </select>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="btn-primary w-full disabled:opacity-50"
            >
              {loading ? 'Encoding...' : 'Encode'}
            </button>
          </form>
        ) : (
          <div className="card text-center">
            <div className="text-5xl mb-4">✅</div>
            <h2 className="text-2xl font-bold mb-4 text-gray-800">Success!</h2>
            <p className="text-gray-600 mb-6">Your data has been encoded successfully</p>
            <button
              onClick={() => {
                setResult(null)
                setCarrier(null)
                setSecret(null)
              }}
              className="btn-primary"
            >
              Encode Another
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
