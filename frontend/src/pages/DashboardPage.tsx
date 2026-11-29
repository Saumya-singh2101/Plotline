import { BookOpen, LogOut } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'

export default function DashboardPage() {
  const navigate = useNavigate()
  const user = useAuthStore((state) => state.user)
  const logout = useAuthStore((state) => state.logout)

  function handleLogout() {
    logout()
    navigate('/login', { replace: true })
  }

  return (
    <main className="min-h-screen bg-[#09090f] text-white">

      <header className="flex items-center justify-between border-b border-white/10 px-8 py-6">

        <div className="flex items-center gap-3 text-2xl font-bold">
          <BookOpen className="text-violet-300" />
          plotline.
        </div>

        <button
          onClick={handleLogout}
          className="flex items-center gap-2 rounded-lg border border-white/10 px-4 py-2 text-sm text-zinc-400 hover:text-white"
        >
          <LogOut size={16} />
          Sign out
        </button>

      </header>

      <section className="mx-auto max-w-5xl px-8 py-20">

        <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-emerald-400/20 bg-emerald-400/10 px-4 py-2 text-xs text-emerald-300">
          <span className="h-2 w-2 rounded-full bg-emerald-400" />
          Authenticated successfully
        </div>

        <h1 className="text-4xl font-semibold">
          Welcome to your workspace.
        </h1>

        <p className="mt-4 text-zinc-400">
          Signed in as {user?.email}
        </p>

        <div className="mt-10 rounded-xl border border-white/10 bg-[#121019] p-8">

          <h2 className="text-xl">
            Your stories
          </h2>

          <p className="mt-3 text-sm text-zinc-500">
            Story management interface coming in the next step.
          </p>

        </div>

      </section>

    </main>
  )
}