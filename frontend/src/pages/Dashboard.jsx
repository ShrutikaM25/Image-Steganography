import { Link } from 'react-router-dom'

export default function Dashboard() {
  return (
    <div className="min-h-screen bg-gray-50 py-12 px-4">
      <div className="max-w-6xl mx-auto">
        <h1 className="text-4xl font-bold text-center mb-4 text-gray-800">Welcome to Steganography</h1>
        <p className="text-center text-gray-600 mb-12">Hide and extract secrets from images, videos, and audio files</p>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          {/* Encode Card */}
          <Link to="/encode" className="card hover:shadow-lg transition transform hover:scale-105">
            <div className="text-5xl mb-4">🔒</div>
            <h2 className="text-2xl font-bold mb-2 text-gray-800">Hide Data</h2>
            <p className="text-gray-600 mb-4">
              Embed text, files, or other data inside images. Only those with the key can extract it.
            </p>
            <div className="text-indigo-600 font-medium">Get Started →</div>
          </Link>

          {/* Decode Card */}
          <Link to="/decode" className="card hover:shadow-lg transition transform hover:scale-105">
            <div className="text-5xl mb-4">🔓</div>
            <h2 className="text-2xl font-bold mb-2 text-gray-800">Extract Data</h2>
            <p className="text-gray-600 mb-4">
              Extract hidden data from images. Upload a file and reveal the secrets within.
            </p>
            <div className="text-indigo-600 font-medium">Get Started →</div>
          </Link>
        </div>

        {/* Features */}
        <div className="mt-20">
          <h2 className="text-3xl font-bold text-center mb-12 text-gray-800">Features</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="card">
              <div className="text-3xl mb-3">🖼️</div>
              <h3 className="font-bold text-gray-800 mb-2">Multiple Formats</h3>
              <p className="text-gray-600">Support for PNG, JPG, MP4, WAV and more</p>
            </div>
            <div className="card">
              <div className="text-3xl mb-3">🔐</div>
              <h3 className="font-bold text-gray-800 mb-2">AES-256 Encryption</h3>
              <p className="text-gray-600">Military-grade encryption for your secrets</p>
            </div>
            <div className="card">
              <div className="text-3xl mb-3">⚡</div>
              <h3 className="font-bold text-gray-800 mb-2">Lightning Fast</h3>
              <p className="text-gray-600">Process large files in seconds</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
