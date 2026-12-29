import { useState } from 'react'
import { NavLink, Link, useNavigate } from 'react-router-dom'
import { Logo, GridIcon, LockIcon, UnlockIcon, LogoutIcon, MenuIcon, XIcon } from './Icons'

const links = [
  { to: '/dashboard', label: 'Dashboard', Icon: GridIcon },
  { to: '/encode', label: 'Hide Data', Icon: LockIcon },
  { to: '/decode', label: 'Extract Data', Icon: UnlockIcon },
]

export default function Navbar({ onLogout }) {
  const navigate = useNavigate()
  const [open, setOpen] = useState(false)

  const handleLogout = () => {
    onLogout()
    navigate('/login')
  }

  const linkClass = ({ isActive }) =>
    `inline-flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition ${
      isActive ? 'bg-white/10 text-white' : 'text-slate-400 hover:bg-white/5 hover:text-white'
    }`

  return (
    <header className="sticky top-0 z-30 border-b border-white/10 bg-ink-950/70 backdrop-blur-xl">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
        <Link to="/dashboard" className="flex items-center gap-3">
          <Logo />
          <span className="text-lg font-bold tracking-tight text-white">
            Stego<span className="gradient-text">Vault</span>
          </span>
        </Link>

        <nav className="hidden items-center gap-1 md:flex">
          {links.map(({ to, label, Icon }) => (
            <NavLink key={to} to={to} className={linkClass}>
              <Icon className="h-4 w-4" />
              {label}
            </NavLink>
          ))}
          <button onClick={handleLogout} className="btn-secondary ml-3 !px-3 !py-2">
            <LogoutIcon className="h-4 w-4" />
            Logout
          </button>
        </nav>

        <button
          className="rounded-lg p-2 text-slate-300 hover:bg-white/10 md:hidden"
          onClick={() => setOpen((o) => !o)}
          aria-label="Toggle menu"
          aria-expanded={open}
        >
          {open ? <XIcon /> : <MenuIcon />}
        </button>
      </div>

      {open && (
        <nav className="flex flex-col gap-1 border-t border-white/10 px-4 py-3 md:hidden">
          {links.map(({ to, label, Icon }) => (
            <NavLink key={to} to={to} className={linkClass} onClick={() => setOpen(false)}>
              <Icon className="h-4 w-4" />
              {label}
            </NavLink>
          ))}
          <button onClick={handleLogout} className="btn-secondary mt-2">
            <LogoutIcon className="h-4 w-4" />
            Logout
          </button>
        </nav>
      )}
    </header>
  )
}
