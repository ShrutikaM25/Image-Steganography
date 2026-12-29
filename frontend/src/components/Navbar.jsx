import { Link, useNavigate } from 'react-router-dom'

export default function Navbar({ onLogout }) {
  const navigate = useNavigate()

  const handleLogout = () => {
    onLogout()
    navigate('/login')
  }

  return (
    <nav className="bg-indigo-600 text-white shadow-lg">
      <div className="max-w-6xl mx-auto px-4 py-4 flex justify-between items-center">
        <Link to="/dashboard" className="text-2xl font-bold">
          🔐 Steganography
        </Link>

        <div className="flex gap-6">
          <Link to="/dashboard" className="hover:text-indigo-200">Dashboard</Link>
          <Link to="/encode" className="hover:text-indigo-200">Hide Data</Link>
          <Link to="/decode" className="hover:text-indigo-200">Extract Data</Link>
          <button onClick={handleLogout} className="hover:text-indigo-200">
            Logout
          </button>
        </div>
      </div>
    </nav>
  )
}
