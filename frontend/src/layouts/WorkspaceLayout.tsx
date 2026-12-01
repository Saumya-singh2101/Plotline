import { useState } from 'react'
import type { ReactNode } from 'react'

import {
  BookOpen,
  LayoutDashboard,
  LibraryBig,
  Users,
  Network,
  GitBranch,
  ShieldCheck,
  Sparkles,
  PanelLeftClose,
  PanelLeftOpen,
  LogOut,
  ChevronRight,
  Menu,
  X,
} from 'lucide-react'

import {
  NavLink,
  useNavigate,
} from 'react-router-dom'

import {
  motion,
  AnimatePresence,
  useReducedMotion,
} from 'framer-motion'

import { useAuthStore } from '../store/authStore'
import { useStoryStore } from '../store/storyStore'

interface WorkspaceLayoutProps {
  children: ReactNode
  title: string
}

const navigation = [
  {
    label: 'Overview',
    icon: LayoutDashboard,
    path: '/dashboard',
    available: true,
  },
  {
    label: 'My stories',
    icon: LibraryBig,
    path: '/stories',
    available: false,
  },
  {
    label: 'Characters',
    icon: Users,
    path: '/characters',
    available: false,
  },
  {
    label: 'World graph',
    icon: Network,
    path: '/graph',
    available: false,
  },
  {
    label: 'Timeline',
    icon: GitBranch,
    path: '/timeline',
    available: false,
  },
  {
    label: 'Continuity',
    icon: ShieldCheck,
    path: '/continuity',
    available: false,
  },
  {
    label: 'AI assistant',
    icon: Sparkles,
    path: '/assistant',
    available: false,
  },
]

export default function WorkspaceLayout({
  children,
  title,
}: WorkspaceLayoutProps) {
  const [collapsed, setCollapsed] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)

  const reduceMotion = useReducedMotion()
  const navigate = useNavigate()

  const user = useAuthStore((state) => state.user)
  const logout = useAuthStore((state) => state.logout)
  const resetStories = useStoryStore((state) => state.reset)

  const email = user?.email || ''
  const displayName = email.split('@')[0] || 'Storyteller'
  const initial = displayName.charAt(0).toUpperCase()

  function handleLogout() {
    resetStories()
    logout()
    navigate('/login', { replace: true })
  }

  function renderSidebar(isMobile = false) {
    const compact = !isMobile && collapsed

    return (
      <div className="flex h-full flex-col">

        <div className="flex h-20 shrink-0 items-center justify-between border-b border-white/5 px-5">

          <NavLink
            to="/dashboard"
            className="flex min-w-0 items-center gap-3"
          >
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-violet-400/20 bg-violet-400/10">
              <BookOpen size={21} className="text-violet-300" />
            </div>

            {!compact && (
              <span
                className="text-2xl font-bold tracking-tight"
                style={{ fontFamily: "'Space Grotesk', sans-serif" }}
              >
                plotline<span className="text-violet-400">.</span>
              </span>
            )}
          </NavLink>

          <button
            type="button"
            onClick={() =>
              isMobile
                ? setMobileOpen(false)
                : setCollapsed(!collapsed)
            }
            aria-label={
              isMobile
                ? 'Close navigation'
                : collapsed
                  ? 'Expand sidebar'
                  : 'Collapse sidebar'
            }
            aria-expanded={isMobile ? mobileOpen : !collapsed}
            className="ml-2 rounded-lg p-1 text-zinc-500 transition hover:bg-white/5 hover:text-violet-300"
          >
            {isMobile ? (
              <X size={18} />
            ) : collapsed ? (
              <PanelLeftOpen size={18} />
            ) : (
              <PanelLeftClose size={18} />
            )}
          </button>

        </div>

        <div className="flex-1 overflow-y-auto px-3 py-7">

          {!compact && (
            <div className="mb-5 px-3 text-[10px] font-semibold uppercase tracking-[0.22em] text-zinc-500">
              Workspace
            </div>
          )}

          <nav
            aria-label="Workspace navigation"
            className="space-y-2"
          >
            {navigation.map((item) => {
              const Icon = item.icon

              const content = (
                <>
                  <Icon size={19} className="shrink-0" />

                  {!compact && (
                    <>
                      <span className="flex-1 truncate">
                        {item.label}
                      </span>

                      {!item.available && (
                        <span className="text-[9px] text-zinc-600">
                          Soon
                        </span>
                      )}
                    </>
                  )}
                </>
              )

              if (!item.available) {
                return (
                  <button
                    key={item.path}
                    type="button"
                    disabled
                    title={`${item.label} - coming soon`}
                    aria-label={`${item.label} - coming soon`}
                    className={`flex w-full cursor-not-allowed items-center gap-3 rounded-lg px-3 py-3 text-left text-sm text-zinc-600 ${
                      compact ? 'justify-center' : ''
                    }`}
                  >
                    {content}
                  </button>
                )
              }

              return (
                <NavLink
                  key={item.path}
                  to={item.path}
                  end
                  title={item.label}
                  aria-label={item.label}
                  onClick={() => setMobileOpen(false)}
                  className={({ isActive }) =>
                    `relative flex items-center gap-3 rounded-lg px-3 py-3 text-sm transition-all duration-200 ${
                      compact ? 'justify-center' : ''
                    } ${
                      isActive
                        ? 'border border-violet-400/15 bg-violet-400/10 text-violet-300'
                        : 'border border-transparent text-zinc-400 hover:bg-white/5 hover:text-white'
                    }`
                  }
                >
                  {({ isActive }) => (
                    <>
                      {isActive && (
                        <span className="absolute left-0 top-3 bottom-3 w-0.5 rounded-full bg-violet-400" />
                      )}

                      {content}
                    </>
                  )}
                </NavLink>
              )
            })}
          </nav>

        </div>

        <div className="shrink-0 border-t border-white/5 p-3">

          {!compact && (
            <div className="mb-3 flex items-center gap-3 rounded-xl bg-white/[0.025] p-3">

              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-violet-500/30 to-indigo-500/20 text-sm font-semibold text-violet-200">
                {initial}
              </div>

              <div className="min-w-0 flex-1">
                <p className="truncate text-sm font-medium text-zinc-200">
                  {displayName}
                </p>

                <p className="mt-1 truncate text-xs text-zinc-500">
                  {email}
                </p>
              </div>

            </div>
          )}

          <button
            type="button"
            onClick={handleLogout}
            title="Sign out"
            aria-label="Sign out"
            className={`flex w-full items-center gap-3 rounded-lg px-3 py-3 text-sm text-zinc-400 transition hover:bg-red-500/10 hover:text-red-300 ${
              compact ? 'justify-center' : ''
            }`}
          >
            <LogOut size={18} />

            {!compact && <span>Sign out</span>}
          </button>

        </div>

      </div>
    )
  }

  return (
    <div
      className="flex h-dvh overflow-hidden bg-[#09090f] text-[#f5f2ed]"
      style={{ fontFamily: "'Outfit', sans-serif" }}
    >

      <motion.aside
        initial={false}
        animate={{ width: collapsed ? 96 : 268 }}
        transition={{ duration: reduceMotion ? 0 : 0.25 }}
        className="hidden shrink-0 overflow-hidden border-r border-white/[0.07] bg-[#111119] lg:block"
      >
        {renderSidebar()}
      </motion.aside>

      <AnimatePresence>
        {mobileOpen && (
          <div className="fixed inset-0 z-50 lg:hidden">

            <motion.button
              type="button"
              aria-label="Close navigation"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: reduceMotion ? 0 : 0.2 }}
              onClick={() => setMobileOpen(false)}
              className="absolute inset-0 bg-black/70 backdrop-blur-sm"
            />

            <motion.aside
              initial={{ x: '-100%' }}
              animate={{ x: 0 }}
              exit={{ x: '-100%' }}
              transition={{ duration: reduceMotion ? 0 : 0.25 }}
              className="relative h-full w-72 max-w-[85vw] border-r border-white/10 bg-[#111119]"
            >
              {renderSidebar(true)}
            </motion.aside>

          </div>
        )}
      </AnimatePresence>

      <div className="flex min-w-0 flex-1 flex-col">

        <header className="flex h-20 shrink-0 items-center justify-between border-b border-white/[0.07] bg-[#09090f]/90 px-5 backdrop-blur-xl md:px-8">

          <div className="flex min-w-0 items-center gap-3">

            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              aria-label="Open navigation"
              aria-expanded={mobileOpen}
              className="rounded-lg p-2 text-zinc-400 hover:bg-white/5 lg:hidden"
            >
              <Menu size={22} />
            </button>

            <span className="hidden text-sm text-zinc-500 sm:inline">
              Workspace
            </span>

            <ChevronRight
              size={14}
              className="hidden text-zinc-600 sm:block"
            />

            <span className="truncate text-sm font-medium text-zinc-200">
              {title}
            </span>

          </div>

          <div className="flex items-center gap-4">

            <div className="hidden items-center gap-2 rounded-full border border-violet-400/15 bg-violet-400/5 px-3 py-1.5 sm:flex">
              <Sparkles size={12} className="text-violet-300" />

              <span className="text-xs text-violet-300">
                Creative workspace
              </span>
            </div>

            <div
              title={email}
              className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-violet-400/20 bg-violet-400/10 text-sm font-semibold text-violet-300"
            >
              {initial}
            </div>

          </div>

        </header>

        <main className="min-h-0 flex-1 overflow-y-auto">
          {children}
        </main>

      </div>

    </div>
  )
}
