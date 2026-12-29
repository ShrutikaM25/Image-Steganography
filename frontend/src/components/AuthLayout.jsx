import { Logo, ShieldIcon, KeyIcon, BoltIcon, ImageIcon } from './Icons'

const points = [
  { Icon: ShieldIcon, title: 'AES-256 encrypted', text: 'Secrets are encrypted before they ever touch a pixel.' },
  { Icon: ImageIcon, title: 'Invisible to the eye', text: 'LSB embedding keeps your image visually identical.' },
  { Icon: BoltIcon, title: 'Fast & private', text: 'Self-hosted processing. Your files stay yours.' },
]

export default function AuthLayout({ title, subtitle, children, footer }) {
  return (
    <div className="grid min-h-screen lg:grid-cols-2">
      <aside className="relative hidden flex-col justify-between overflow-hidden p-12 lg:flex">
        <div className="absolute -left-24 top-1/3 h-72 w-72 animate-float rounded-full bg-indigo-500/20 blur-3xl" />
        <div className="absolute bottom-10 right-0 h-64 w-64 animate-float rounded-full bg-cyan-400/10 blur-3xl [animation-delay:2s]" />

        <div className="relative flex items-center gap-3">
          <Logo className="h-10 w-10" />
          <span className="text-xl font-bold text-white">
            Stego<span className="gradient-text">Vault</span>
          </span>
        </div>

        <div className="relative max-w-md">
          <h2 className="text-4xl font-extrabold leading-tight tracking-tight text-white">
            Hide secrets in <span className="gradient-text">plain sight.</span>
          </h2>
          <p className="mt-4 text-slate-400">
            Production-grade steganography for images, with encryption built in.
          </p>

          <ul className="mt-10 space-y-5">
            {points.map(({ Icon, title, text }) => (
              <li key={title} className="flex gap-4">
                <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-white/5 text-indigo-300 ring-1 ring-white/10">
                  <Icon className="h-5 w-5" />
                </span>
                <div>
                  <p className="font-semibold text-white">{title}</p>
                  <p className="text-sm text-slate-400">{text}</p>
                </div>
              </li>
            ))}
          </ul>
        </div>

        <p className="relative text-xs text-slate-500">&copy; {new Date().getFullYear()} StegoVault</p>
      </aside>

      <main className="flex items-center justify-center px-4 py-12">
        <div className="w-full max-w-md animate-fade-up">
          <div className="mb-8 flex items-center gap-3 lg:hidden">
            <Logo />
            <span className="text-lg font-bold text-white">
              Stego<span className="gradient-text">Vault</span>
            </span>
          </div>

          <div className="glass p-8">
            <div className="mb-6 flex items-center gap-3">
              <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-500/15 text-indigo-300">
                <KeyIcon className="h-5 w-5" />
              </span>
              <div>
                <h1 className="text-2xl font-bold tracking-tight text-white">{title}</h1>
                <p className="text-sm text-slate-400">{subtitle}</p>
              </div>
            </div>
            {children}
          </div>

          <p className="mt-6 text-center text-sm text-slate-400">{footer}</p>
        </div>
      </main>
    </div>
  )
}
