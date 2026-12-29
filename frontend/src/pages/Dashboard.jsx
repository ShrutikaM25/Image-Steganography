import { Link } from 'react-router-dom'
import {
  LockIcon,
  UnlockIcon,
  ShieldIcon,
  ImageIcon,
  BoltIcon,
  FilmIcon,
  WaveIcon,
  ArrowRightIcon,
} from '../components/Icons'

const actions = [
  {
    to: '/encode',
    title: 'Hide Data',
    text: 'Embed a secret file or message inside an image. Only the right extraction can reveal it.',
    Icon: LockIcon,
    accent: 'from-indigo-500/20 to-violet-500/5',
    iconBg: 'bg-indigo-500/20 text-indigo-300',
  },
  {
    to: '/decode',
    title: 'Extract Data',
    text: 'Upload a stego image and recover the hidden payload in one click.',
    Icon: UnlockIcon,
    accent: 'from-cyan-500/20 to-sky-500/5',
    iconBg: 'bg-cyan-500/20 text-cyan-300',
  },
]

const features = [
  { Icon: ImageIcon, title: 'Lossless LSB', text: 'PNG-safe embedding that is invisible to the eye.' },
  { Icon: ShieldIcon, title: 'AES-256 ready', text: 'PBKDF2 key derivation and authenticated encryption.' },
  { Icon: BoltIcon, title: 'Lightning fast', text: 'Vectorised processing handles large images in seconds.' },
]

const roadmap = [
  { Icon: FilmIcon, label: 'Video steganography' },
  { Icon: WaveIcon, label: 'Audio steganography' },
]

export default function Dashboard() {
  return (
    <div className="mx-auto max-w-6xl px-4 py-12">
      <section className="stagger">
        <span className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-3 py-1 text-xs font-medium text-slate-300">
          <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
          All systems operational
        </span>
        <h1 className="mt-5 max-w-2xl text-4xl font-extrabold tracking-tight text-white sm:text-5xl">
          Your private <span className="gradient-text">steganography</span> workspace
        </h1>
        <p className="mt-4 max-w-xl text-slate-400">
          Conceal and recover data inside images with military-grade encryption. Pick a task to get started.
        </p>
      </section>

      <section className="stagger mt-10 grid gap-6 md:grid-cols-2">
        {actions.map(({ to, title, text, Icon, accent, iconBg }) => (
          <Link
            key={to}
            to={to}
            className={`group relative overflow-hidden rounded-2xl border border-white/10 bg-gradient-to-br ${accent} p-7 backdrop-blur-xl transition duration-300 hover:-translate-y-1 hover:border-white/20 hover:shadow-2xl hover:shadow-indigo-500/10`}
          >
            <span className={`flex h-12 w-12 items-center justify-center rounded-xl ${iconBg}`}>
              <Icon className="h-6 w-6" />
            </span>
            <h2 className="mt-5 text-2xl font-bold text-white">{title}</h2>
            <p className="mt-2 text-sm leading-relaxed text-slate-400">{text}</p>
            <span className="mt-6 inline-flex items-center gap-2 text-sm font-semibold text-white">
              Get started
              <ArrowRightIcon className="h-4 w-4 transition group-hover:translate-x-1" />
            </span>
          </Link>
        ))}
      </section>

      <section className="mt-16">
        <h2 className="text-sm font-semibold uppercase tracking-widest text-slate-500">Why StegoVault</h2>
        <div className="stagger mt-5 grid gap-4 md:grid-cols-3">
          {features.map(({ Icon, title, text }) => (
            <div key={title} className="card">
              <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-white/5 text-indigo-300 ring-1 ring-white/10">
                <Icon className="h-5 w-5" />
              </span>
              <h3 className="mt-4 font-semibold text-white">{title}</h3>
              <p className="mt-1 text-sm text-slate-400">{text}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="mt-10 flex flex-wrap items-center gap-3">
        <span className="text-xs font-semibold uppercase tracking-widest text-slate-500">Coming next</span>
        {roadmap.map(({ Icon, label }) => (
          <span
            key={label}
            className="inline-flex items-center gap-2 rounded-full border border-dashed border-white/15 px-3 py-1.5 text-xs text-slate-400"
          >
            <Icon className="h-3.5 w-3.5" />
            {label}
          </span>
        ))}
      </section>
    </div>
  )
}
