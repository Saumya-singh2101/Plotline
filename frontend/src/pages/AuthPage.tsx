import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'

import {
  BookOpen,
  ArrowRight,
  ArrowLeft,
  Eye,
  EyeOff,
  Mail,
  LockKeyhole,
  LoaderCircle,
  AlertCircle,
  CheckCircle,
  Sparkles,
} from 'lucide-react'

import { useAuthStore } from '../store/authStore'

interface AuthPageProps {
  mode: 'login' | 'register'
}

export default function AuthPage({ mode }: AuthPageProps) {
  const navigate = useNavigate()

  const isLogin = mode === 'login'

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [validationError, setValidationError] = useState('')
  const [success, setSuccess] = useState(false)

  const {
    login,
    register,
    isLoading,
    error,
    clearError,
  } = useAuthStore()

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    setValidationError('')
    clearError()

    if (!email.trim() || !password) {
      setValidationError('Please fill in all required fields.')
      return
    }

    if (!isLogin && password.length < 8) {
      setValidationError(
        'Password must contain at least 8 characters.'
      )
      return
    }

    if (!isLogin && password !== confirmPassword) {
      setValidationError('Passwords do not match.')
      return
    }

    if (isLogin) {
      const authenticated = await login(
        email.trim(),
        password
      )

      if (authenticated) {
        navigate('/dashboard', { replace: true })
      }
    } else {
      const registered = await register(
        email.trim(),
        password
      )

      if (registered) {
        setSuccess(true)
        setPassword('')
        setConfirmPassword('')
      }
    }
  }

  const displayedError = validationError || error

  return (
    <main className="min-h-screen grid bg-[#09090f] text-[#f5f2ed] lg:grid-cols-2">

      {/* Left visual panel */}

      <section className="relative hidden overflow-hidden border-r border-white/10 bg-[#100d18] p-16 lg:flex lg:flex-col lg:justify-between">

        <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_center,#302047,transparent_70%)]" />

        <Link
          to="/"
          className="relative z-10 flex items-center gap-3 text-2xl font-bold tracking-tight"
        >
          <BookOpen className="text-violet-300" size={28} />
          plotline.
        </Link>

        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7 }}
          className="relative z-10"
        >
          <div className="mb-8 flex items-center gap-3 text-xs uppercase tracking-[0.25em] text-violet-300">
            <Sparkles size={16} />
            Beyond the written page
          </div>

          <h1
            className="text-6xl leading-tight xl:text-7xl"
            style={{
              fontFamily: "'Playfair Display', Georgia, serif",
            }}
          >
            Every world
            <br />
            begins with
            <br />
            <em className="text-violet-300">
              a story.
            </em>
          </h1>

          <p className="mt-8 max-w-sm text-sm leading-8 text-zinc-400">
            A space for extraordinary imagination.
            Build characters, connect narratives and discover
            the intelligence behind your fictional universe.
          </p>

          <div className="mt-12 h-px w-24 bg-violet-400/40" />
        </motion.div>

        <div className="relative z-10 text-xs tracking-wide text-zinc-500">
          PLOTLINE — STORY & WORLD INTELLIGENCE
        </div>

      </section>

      {/* Right authentication panel */}

      <section className="relative flex min-h-screen items-center justify-center px-6 py-24 sm:px-12">

        <Link
          to="/"
          className="absolute left-6 top-8 flex items-center gap-2 text-sm text-zinc-400 transition hover:text-white sm:left-12"
        >
          <ArrowLeft size={16} />
          Back to home
        </Link>

        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="w-full max-w-md"
        >
          <div className="mb-8 flex h-12 w-12 items-center justify-center rounded-xl border border-violet-400/20 bg-violet-400/10">
            <BookOpen size={24} className="text-violet-300" />
          </div>

          <div className="mb-3 text-xs uppercase tracking-[0.2em] text-violet-300">
            {isLogin ? 'Welcome back' : 'Begin your journey'}
          </div>

          <h2
            className="text-4xl leading-tight sm:text-5xl"
            style={{
              fontFamily: "'Playfair Display', Georgia, serif",
            }}
          >
            {isLogin
              ? 'Return to your worlds.'
              : 'Create your universe.'}
          </h2>

          <p className="mb-10 mt-4 text-sm leading-7 text-zinc-400">
            {isLogin
              ? 'Sign in to continue building your stories.'
              : 'Your next extraordinary story starts here.'}
          </p>

          {success ? (
            <div className="rounded-xl border border-emerald-500/20 bg-emerald-500/5 p-6">

              <CheckCircle
                size={28}
                className="mb-4 text-emerald-400"
              />

              <h3 className="text-lg font-semibold">
                Registration successful
              </h3>

              <p className="mt-3 text-sm leading-7 text-zinc-400">
                Your account has been created.
                If email verification is required,
                check your inbox before signing in.
              </p>

              <Link
                to="/login"
                className="mt-6 inline-flex items-center gap-2 text-sm text-violet-300"
              >
                Continue to sign in
                <ArrowRight size={16} />
              </Link>

            </div>
          ) : (
            <form
              onSubmit={handleSubmit}
              className="space-y-5"
            >

              {displayedError && (
                <div
                  role="alert"
                  className="flex items-start gap-3 rounded-lg border border-red-500/20 bg-red-500/10 p-4 text-sm text-red-300"
                >
                  <AlertCircle
                    size={18}
                    className="mt-0.5 shrink-0"
                  />
                  {displayedError}
                </div>
              )}

              <div>
                <label
                  htmlFor="email"
                  className="mb-2 block text-sm text-zinc-300"
                >
                  Email address
                </label>

                <div className="relative">

                  <Mail
                    size={18}
                    className="absolute left-4 top-1/2 -translate-y-1/2 text-zinc-500"
                  />

                  <input
                    id="email"
                    type="email"
                    value={email}
                    onChange={(event) =>
                      setEmail(event.target.value)
                    }
                    autoComplete="email"
                    placeholder="you@example.com"
                    required
                    disabled={isLoading}
                    className="w-full rounded-lg border border-[#302a3d] bg-[#121019] py-4 pl-12 pr-4 text-sm outline-none transition focus:border-violet-400"
                  />

                </div>
              </div>

              <div>

                <label
                  htmlFor="password"
                  className="mb-2 block text-sm text-zinc-300"
                >
                  Password
                </label>

                <div className="relative">

                  <LockKeyhole
                    size={18}
                    className="absolute left-4 top-1/2 -translate-y-1/2 text-zinc-500"
                  />

                  <input
                    id="password"
                    type={showPassword ? 'text' : 'password'}
                    value={password}
                    onChange={(event) =>
                      setPassword(event.target.value)
                    }
                    autoComplete={
                      isLogin
                        ? 'current-password'
                        : 'new-password'
                    }
                    placeholder="Enter your password"
                    required
                    disabled={isLoading}
                    className="w-full rounded-lg border border-[#302a3d] bg-[#121019] py-4 pl-12 pr-12 text-sm outline-none transition focus:border-violet-400"
                  />

                  <button
                    type="button"
                    aria-label={
                      showPassword
                        ? 'Hide password'
                        : 'Show password'
                    }
                    onClick={() =>
                      setShowPassword(!showPassword)
                    }
                    className="absolute right-4 top-1/2 -translate-y-1/2 text-zinc-500 hover:text-white"
                  >
                    {showPassword
                      ? <EyeOff size={18} />
                      : <Eye size={18} />}
                  </button>

                </div>
              </div>

              {!isLogin && (
                <div>
                  <label
                    htmlFor="confirmPassword"
                    className="mb-2 block text-sm text-zinc-300"
                  >
                    Confirm password
                  </label>

                  <input
                    id="confirmPassword"
                    type={showPassword ? 'text' : 'password'}
                    value={confirmPassword}
                    onChange={(event) =>
                      setConfirmPassword(event.target.value)
                    }
                    autoComplete="new-password"
                    placeholder="Confirm your password"
                    required
                    disabled={isLoading}
                    className="w-full rounded-lg border border-[#302a3d] bg-[#121019] px-4 py-4 text-sm outline-none transition focus:border-violet-400"
                  />

                  <p className="mt-2 text-xs text-zinc-500">
                    Use at least 8 characters.
                  </p>
                </div>
              )}

              <button
                type="submit"
                disabled={isLoading}
                className="mt-4 flex w-full items-center justify-center gap-3 rounded-lg bg-[#d9c9f8] px-6 py-4 text-sm font-semibold text-[#181020] transition hover:bg-[#eee4ff] disabled:cursor-not-allowed disabled:opacity-50"
              >
                {isLoading ? (
                  <>
                    <LoaderCircle
                      size={18}
                      className="animate-spin"
                    />
                    Please wait...
                  </>
                ) : (
                  <>
                    {isLogin ? 'Sign in' : 'Create account'}
                    <ArrowRight size={18} />
                  </>
                )}
              </button>

            </form>
          )}

          <div className="mt-8 border-t border-white/10 pt-6 text-center text-sm text-zinc-400">

            {isLogin
              ? "Don't have an account?"
              : 'Already have an account?'}

            {' '}

            <Link
              to={isLogin ? '/register' : '/login'}
              onClick={clearError}
              className="font-medium text-violet-300 hover:text-violet-200"
            >
              {isLogin ? 'Create one' : 'Sign in'}
            </Link>

          </div>

        </motion.div>

      </section>

    </main>
  )
}