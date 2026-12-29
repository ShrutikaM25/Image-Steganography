import { useEffect, useRef, useState } from 'react'
import { UploadIcon, FileIcon, XIcon } from './Icons'

function formatSize(bytes) {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
}

export default function Dropzone({ file, onFile, accept, label, hint, preview = false }) {
  const inputRef = useRef(null)
  const [dragging, setDragging] = useState(false)
  const [previewUrl, setPreviewUrl] = useState(null)

  useEffect(() => {
    if (preview && file && file.type.startsWith('image/')) {
      const url = URL.createObjectURL(file)
      setPreviewUrl(url)
      return () => URL.revokeObjectURL(url)
    }
    setPreviewUrl(null)
  }, [file, preview])

  const handleDrop = (e) => {
    e.preventDefault()
    setDragging(false)
    const dropped = e.dataTransfer.files?.[0]
    if (dropped) onFile(dropped)
  }

  const clear = (e) => {
    e.stopPropagation()
    onFile(null)
    if (inputRef.current) inputRef.current.value = ''
  }

  return (
    <div>
      {label && <span className="label">{label}</span>}
      <div
        role="button"
        tabIndex={0}
        onClick={() => inputRef.current?.click()}
        onKeyDown={(e) => (e.key === 'Enter' || e.key === ' ') && inputRef.current?.click()}
        onDragOver={(e) => {
          e.preventDefault()
          setDragging(true)
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
        className={`group relative cursor-pointer overflow-hidden rounded-2xl border-2 border-dashed transition focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400/70 ${
          dragging
            ? 'border-indigo-400 bg-indigo-500/10'
            : file
            ? 'border-emerald-400/40 bg-emerald-500/5'
            : 'border-white/15 bg-white/[0.02] hover:border-indigo-400/50 hover:bg-indigo-500/5'
        }`}
      >
        <input
          ref={inputRef}
          type="file"
          accept={accept}
          className="hidden"
          onChange={(e) => onFile(e.target.files?.[0] || null)}
        />

        {file ? (
          <div className="flex items-center gap-4 p-4">
            {previewUrl ? (
              <img src={previewUrl} alt="Preview" className="h-20 w-20 rounded-xl object-cover ring-1 ring-white/10" />
            ) : (
              <span className="flex h-14 w-14 items-center justify-center rounded-xl bg-white/5 text-indigo-300">
                <FileIcon className="h-7 w-7" />
              </span>
            )}
            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-medium text-slate-100">{file.name}</p>
              <p className="text-xs text-slate-400">{formatSize(file.size)}</p>
            </div>
            <button
              type="button"
              onClick={clear}
              aria-label="Remove file"
              className="rounded-lg p-2 text-slate-400 transition hover:bg-white/10 hover:text-white"
            >
              <XIcon className="h-4 w-4" />
            </button>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-2 px-6 py-10 text-center">
            <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-indigo-500/15 text-indigo-300 transition group-hover:scale-110">
              <UploadIcon className="h-6 w-6" />
            </span>
            <p className="text-sm text-slate-300">
              <span className="font-semibold text-indigo-300">Click to upload</span> or drag and drop
            </p>
            {hint && <p className="text-xs text-slate-500">{hint}</p>}
          </div>
        )}
      </div>
    </div>
  )
}
