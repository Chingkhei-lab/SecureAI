import { FileText, Shield, LogOut } from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'

const stats = [
  {
    label: 'TOTAL SUBMISSIONS',
    value: '4',
    valueClass: 'text-cyan-400',
    subtext: 'Lifetime scans',
  },
  {
    label: 'PENDING AUDITS',
    value: '1',
    valueClass: 'text-orange-400',
    subtext: 'Queue processing',
  },
  {
    label: 'COMPLETED SCANS',
    value: '3',
    valueClass: 'text-green-400',
    subtext: 'Ready for evaluation',
  },
  {
    label: 'ACCOUNT LIMITS',
    value: '176 / 200',
    valueClass: 'text-cyan-400',
    subtext: 'Credits remaining',
  },
]

const ledgerRows = [
  {
    name: 'Thesis_Final_Draft.pdf',
    date: 'Jun 4, 2026',
    status: 'Completed',
    statusClass: 'text-green-400',
    dotClass: 'bg-green-400',
  },
  {
    name: 'Literature_Review.docx',
    date: 'Jun 3, 2026',
    status: 'Pending',
    statusClass: 'text-orange-400',
    dotClass: 'bg-orange-400',
  },
  {
    name: 'Research_Outline.txt',
    date: 'Jun 2, 2026',
    status: 'Completed',
    statusClass: 'text-green-400',
    dotClass: 'bg-green-400',
  },
]

function Dashboard() {
  const navigate = useNavigate();
  // Check if token exists in session storage
  const isLoggedIn = !!sessionStorage.getItem('access_token');

  const handleSignOut = () => {
    sessionStorage.removeItem('access_token');
    navigate('/login');
  };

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

      <main className="mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8 lg:py-8">
        <section className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6 shadow-2xl shadow-black/20 backdrop-blur sm:p-8">
          <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <div className="inline-flex items-center rounded-full border border-cyan-400/30 bg-cyan-400/10 px-3 py-1 text-xs font-semibold tracking-[0.24em] text-cyan-300">
                • STUDENT PORTAL
              </div>
              <h1 className="mt-4 text-3xl font-semibold tracking-tight text-white sm:text-4xl">
                Welcome back, Investigator
              </h1>
              <p className="mt-3 max-w-2xl text-sm leading-6 text-slate-400 sm:text-base">
                Review document submissions, monitor audit status, and generate
                secure reports from one central workspace.
              </p>
            </div>
            <div className="flex lg:justify-end">
              <Link 
                to="/verify" 
                className="inline-flex items-center gap-2 rounded-full bg-cyan-400 px-5 py-3 text-sm font-semibold text-slate-950 transition-colors hover:bg-cyan-300"
              >
                <span className="text-lg leading-none">+</span>
                Upload New Document
              </Link>
            </div>
          </div>
        </section>

        <section className="mt-6 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          {stats.map((stat) => (
            <article
              key={stat.label}
              className="rounded-xl border border-slate-800 bg-slate-900 p-4"
            >
              <p className="text-xs font-semibold tracking-[0.24em] text-slate-500">
                {stat.label}
              </p>
              <p className={`mt-4 text-4xl font-semibold tracking-tight ${stat.valueClass}`}>
                {stat.value}
              </p>
              <p className="mt-2 text-sm text-slate-400">{stat.subtext}</p>
            </article>
          ))}
        </section>

        <section className="mt-6 overflow-hidden rounded-2xl border border-slate-800 bg-slate-900/80">
          <div className="border-b border-slate-800 px-4 py-4 sm:px-6">
            <h2 className="text-sm font-semibold uppercase tracking-[0.28em] text-slate-400">
              Document Audit Ledger
            </h2>
          </div>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-800">
              <thead>
                <tr className="text-left text-[11px] font-semibold uppercase tracking-[0.28em] text-slate-500">
                  <th className="px-4 py-3 sm:px-6">Filename</th>
                  <th className="px-4 py-3 sm:px-6">Upload Date</th>
                  <th className="px-4 py-3 sm:px-6">Status</th>
                  <th className="px-4 py-3 sm:px-6">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800">
                {ledgerRows.map((row) => (
                  <tr key={row.name} className="text-sm text-slate-300">
                    <td className="px-4 py-4 sm:px-6">
                      <div className="flex items-center gap-3">
                        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-slate-800 text-cyan-400">
                          <FileText className="h-5 w-5" />
                        </div>
                        <div>
                          <p className="font-medium text-white">{row.name}</p>
                          <p className="mt-0.5 text-xs text-slate-500">SecureAI document</p>
                        </div>
                      </div>
                    </td>
                    <td className="px-4 py-4 text-slate-400 sm:px-6">{row.date}</td>
                    <td className="px-4 py-4 sm:px-6">
                      <span className={`inline-flex items-center gap-2 text-sm font-medium ${row.statusClass}`}>
                        <span className={`h-2 w-2 rounded-full ${row.dotClass}`} />
                        {row.status}
                      </span>
                    </td>
                    <td className="px-4 py-4 sm:px-6">
                      <button className="text-sm font-medium text-slate-400 transition-colors hover:text-white">
                        View Report &gt;
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </main>
    </div>
  )
}

export default Dashboard
