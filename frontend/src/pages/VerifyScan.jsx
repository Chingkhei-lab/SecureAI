import { useRef, useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { Shield, UploadCloud, LogOut } from 'lucide-react'

import client from '../api/client.js'

function VerifyScan() {
  const inputRef = useRef(null)
  const navigate = useNavigate()
  const [isUploading, setIsUploading] = useState(false)

  const isLoggedIn = !!sessionStorage.getItem('access_token')
  const handleSignOut = () => {
    sessionStorage.removeItem('access_token')
    navigate('/login')
  }

  const handleBrowseClick = () => {
    inputRef.current?.click()
  }

  const handleFileUpload = async (event) => {
    const file = event.target.files?.[0]
    if (!file) return

    setIsUploading(true)

    try {
      const formData = new FormData()
      formData.append('file', file)

      const uploadResponse = await client.post('/documents/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      const documentId = uploadResponse.data?.document_id
      if (!documentId) {
        throw new Error('Upload completed but no document ID was returned.')
      }

      await client.post(`/analysis/analyse/${documentId}`)
      navigate(`/report/${documentId}`)
    } catch (error) {
      const message =
        error?.response?.data?.detail || error?.message || 'Upload failed. Please try again.'
      window.alert(message)
    } finally {
      setIsUploading(false)
      event.target.value = ''
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="border-b border-slate-800 bg-slate-950">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-8">
            <div className="flex items-center gap-2">
              <Shield className="h-6 w-6 text-cyan-400" />
              <span className="text-lg font-semibold tracking-tight text-cyan-400">
                SecureAI
              </span>
            </div>
            <nav className="hidden items-center gap-6 text-sm text-slate-400 md:flex">
              <Link to="/dashboard" className="transition-colors hover:text-white">
                Dashboard
              </Link>
              <Link to="/verify" className="transition-colors hover:text-white">
                Verify Scan
              </Link>
            </nav>
          </div>
          <div className="flex items-center gap-3">
            {isLoggedIn ? (
              <button
                onClick={handleSignOut}
                className="inline-flex items-center gap-2 rounded-full border border-slate-700 px-4 py-2 text-sm font-medium text-slate-200 transition-colors hover:border-slate-500 hover:text-white hover:bg-slate-800"
              >
                <LogOut className="h-4 w-4" />
                Sign Out
              </button>
            ) : (
              <>
                <Link
                  to="/login"
                  className="rounded-full border border-slate-700 px-4 py-2 text-sm font-medium text-slate-200 transition-colors hover:border-slate-500 hover:text-white"
                >
                  Sign In
                </Link>
                <Link
                  to="/register"
                  className="rounded-full bg-cyan-400 px-4 py-2 text-sm font-semibold text-slate-950 transition-colors hover:bg-cyan-300"
                >
                  Sign Up
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      <main className="mx-auto flex min-h-[calc(100vh-73px)] max-w-6xl flex-col px-4 py-10 sm:px-6 lg:px-8 lg:py-16">
        <section className="text-center">
          <h1 className="text-3xl font-semibold tracking-tight text-white sm:text-5xl">
            Verify Document <span className="text-cyan-400">Authenticity</span>
          </h1>
          <p className="mx-auto mt-4 max-w-3xl text-sm leading-6 text-slate-400 sm:text-base">
            Upload your writing to crosscheck against known AI generation patterns and
            academic similarity directories.
          </p>
        </section>

        <section className="mx-auto mt-10 w-full max-w-4xl rounded-2xl border border-slate-800 bg-slate-900 p-5 shadow-2xl shadow-black/30">
          <div className="flex items-center justify-between rounded-t-xl border border-slate-800 bg-slate-950/60 px-4 py-3">
            <div className="flex items-center gap-2">
              <span className="h-3 w-3 rounded-full bg-red-400" />
              <span className="h-3 w-3 rounded-full bg-yellow-400" />
              <span className="h-3 w-3 rounded-full bg-green-400" />
            </div>
            <p className="text-[10px] font-medium tracking-[0.32em] text-slate-500 sm:text-xs">
              SYSTEM_INGEST_SUITE // SCAN_PORTAL
            </p>
            <div className="w-12" />
          </div>

          <div className="flex items-center justify-between px-2 pb-4 pt-5 sm:px-4">
            <p className="text-[10px] font-semibold tracking-[0.28em] text-slate-500">
              ACCEPTED FORMATS
            </p>
            <div className="flex items-center gap-2 text-[10px] font-semibold uppercase tracking-[0.22em] text-slate-300">
              <span className="rounded-full border border-slate-700 bg-slate-950 px-3 py-1">
                .PDF
              </span>
              <span className="rounded-full border border-slate-700 bg-slate-950 px-3 py-1">
                .DOCX
              </span>
              <span className="rounded-full border border-slate-700 bg-slate-950 px-3 py-1">
                .TXT
              </span>
            </div>
          </div>

          <div className="px-2 pb-2 sm:px-4 sm:pb-4">
            <div className="flex min-h-[420px] items-center justify-center rounded-xl border-2 border-dashed border-slate-700 bg-slate-900/50 px-6 py-10 text-center">
              <div className="max-w-lg">
                <UploadCloud className="mx-auto h-14 w-14 text-slate-500" />
                <p className="mt-5 text-lg font-medium text-slate-200">
                  {isUploading ? (
                    'Uploading and analyzing... Please wait.'
                  ) : (
                    <>
                      Drag & drop your document here, or{' '}
                      <button
                        type="button"
                        onClick={handleBrowseClick}
                        className="text-cyan-400 transition-colors hover:text-cyan-300"
                      >
                        browse files
                      </button>
                    </>
                  )}
                </p>
                <p className="mt-3 text-sm text-slate-500">
                  Maximum file allocation size: 15MB
                </p>
              </div>
            </div>
          </div>

          <input
            ref={inputRef}
            type="file"
            accept=".pdf,.docx,.txt"
            className="hidden"
            onChange={handleFileUpload}
          />
        </section>
      </main>
    </div>
  )
}

export default VerifyScan