import { useEffect, useState } from 'react'
import { Link, useParams, useNavigate } from 'react-router-dom'
import { Download, Loader2, Shield, LogOut } from 'lucide-react'

import client from '../api/client.js'

function Report() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [report, setReport] = useState(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isDownloading, setIsDownloading] = useState(false)

  const isLoggedIn = !!sessionStorage.getItem('access_token')
  const handleSignOut = () => {
    sessionStorage.removeItem('access_token')
    navigate('/login')
  }

  useEffect(() => {
    let isMounted = true

    const fetchReport = async () => {
      try {
        const response = await client.get('/analysis/reports/' + id)
        if (isMounted) {
          setReport(response.data)
        }
      } catch (error) {
        window.alert(error?.response?.data?.detail || 'Unable to load report.')
      } finally {
        if (isMounted) {
          setIsLoading(false)
        }
      }
    }

    fetchReport()

    return () => {
      isMounted = false
    }
  }, [id])

  const handleDownloadPdf = async () => {
    try {
      setIsDownloading(true)
      const response = await client.get('/analysis/reports/' + id + '/pdf', {
        responseType: 'blob',
      })
      const fileUrl = window.URL.createObjectURL(new Blob([response.data], { type: 'application/pdf' }))
      window.open(fileUrl)
    } catch (error) {
      window.alert(error?.response?.data?.detail || 'Unable to load PDF report.')
    } finally {
      setIsDownloading(false)
    }
  }

  const aiPercent = Number((report?.ai_score ?? 0) * 100)
  const plagiarismPercent = Number(report?.plagiarism_score ?? 0)
  const gradeLevel = report?.grade_level ?? '—'
  const verdict = report?.verdict ?? 'Pending'
  const sources = Array.isArray(report?.sources) ? report.sources : []

  const aiColor = aiPercent > 50 ? 'text-red-400' : 'text-green-400'
  const plagiarismColor = plagiarismPercent > 25 ? 'text-red-400' : 'text-green-400'

  const Navbar = () => (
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
  )

  if (isLoading) {
    return (
      <div className="min-h-screen bg-slate-950 text-slate-100">
        <Navbar />
        <div className="flex min-h-[calc(100vh-73px)] items-center justify-center">
          <div className="flex items-center gap-3 text-slate-300">
            <Loader2 className="h-6 w-6 animate-spin text-cyan-400" />
            <span className="text-sm font-medium">Loading report...</span>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <Navbar />

      <main className="mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8 lg:py-8">
        <section className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6 shadow-2xl shadow-black/20 backdrop-blur sm:p-8">
          <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <div className="inline-flex items-center rounded-full border border-cyan-400/30 bg-cyan-400/10 px-3 py-1 text-xs font-semibold tracking-[0.24em] text-cyan-300">
                {verdict}
              </div>
              <h1 className="mt-4 text-3xl font-semibold tracking-tight text-white sm:text-4xl">
                Analysis Report
              </h1>
              <p className="mt-3 max-w-2xl text-sm leading-6 text-slate-400 sm:text-base">
                Review the analysis scores and flagged sources for this submitted document.
              </p>
            </div>
            <div className="flex lg:justify-end">
              <button
                type="button"
                onClick={handleDownloadPdf}
                disabled={isDownloading}
                className="inline-flex items-center gap-2 rounded-full bg-cyan-400 px-5 py-3 text-sm font-semibold text-slate-950 transition-colors hover:bg-cyan-300 disabled:cursor-not-allowed disabled:opacity-70"
              >
                {isDownloading ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Download className="h-4 w-4" />
                )}
                Download PDF
              </button>
            </div>
          </div>
        </section>

        <section className="mt-6 grid gap-6 md:grid-cols-3">
          <article className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
            <p className="text-xs font-semibold tracking-[0.24em] text-slate-500">
              AI PROBABILITY
            </p>
            <p className={`mt-4 text-4xl font-semibold tracking-tight ${aiColor}`}>
              {aiPercent.toFixed(1)}%
            </p>
          </article>
          <article className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
            <p className="text-xs font-semibold tracking-[0.24em] text-slate-500">
              PLAGIARISM MATCH
            </p>
            <p className={`mt-4 text-4xl font-semibold tracking-tight ${plagiarismColor}`}>
              {plagiarismPercent.toFixed(1)}%
            </p>
          </article>
          <article className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
            <p className="text-xs font-semibold tracking-[0.24em] text-slate-500">
              READABILITY (GRADE LEVEL)
            </p>
            <p className="mt-4 text-4xl font-semibold tracking-tight text-cyan-400">
              {gradeLevel}
            </p>
          </article>
        </section>

        <section className="mt-6 overflow-hidden rounded-2xl border border-slate-800 bg-slate-900/80">
          <div className="border-b border-slate-800 px-4 py-4 sm:px-6">
            <h2 className="text-sm font-semibold uppercase tracking-[0.28em] text-slate-400">
              Flagged Sources
            </h2>
          </div>
          <div className="px-4 py-5 sm:px-6">
            {sources.length === 0 ? (
              <p className="text-sm text-slate-400">No plagiarism detected.</p>
            ) : (
              <div className="space-y-4">
                {sources.map((source) => (
                  <div
                    key={source.id}
                    className="rounded-xl border border-slate-800 bg-slate-950/60 p-4"
                  >
                    <p className="text-sm font-medium text-slate-200">
                      Similarity: {Number(source.similarity_score ?? 0).toFixed(4)}
                    </p>
                    <p className="mt-2 text-sm leading-6 text-slate-400">
                      {source.matched_text}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </section>
      </main>
    </div>
  )
}

export default Report
