import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'

import {
  BookOpen,
  Plus,
  Search,
  Sparkles,
  ArrowUpRight,
  RefreshCw,
  LoaderCircle,
  AlertCircle,
  LibraryBig,
  Layers,
  Clock,
  X,
} from 'lucide-react'

import {
  motion,
  AnimatePresence,
  useReducedMotion,
} from 'framer-motion'

import WorkspaceLayout from '../layouts/WorkspaceLayout'

import { useAuthStore } from '../store/authStore'
import { useStoryStore } from '../store/storyStore'

const palettes = [
  'from-violet-950 via-indigo-950 to-[#111119]',
  'from-emerald-950 via-teal-950 to-[#111119]',
  'from-rose-950 via-purple-950 to-[#111119]',
  'from-blue-950 via-cyan-950 to-[#111119]',
  'from-amber-950 via-orange-950 to-[#111119]',
]

function getStoryPalette(value: string) {
  let hash = 0

  for (const character of value) {
    hash = (hash * 31 + character.charCodeAt(0)) >>> 0
  }

  return palettes[hash % palettes.length]
}

function formatDate(value: string) {
  const date = new Date(value)

  if (Number.isNaN(date.getTime())) {
    return 'Date unavailable'
  }

  return date.toLocaleDateString(undefined, {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  })
}

export default function DashboardPage() {
  const user = useAuthStore((state) => state.user)

  const {
    stories,
    fetchStories,
    createStory,
    isLoading,
    isSubmitting,
    error,
    clearError,
  } = useStoryStore()

  const reduceMotion = useReducedMotion()

  const [search, setSearch] = useState('')
  const [genreFilter, setGenreFilter] = useState('')
  const [modalOpen, setModalOpen] = useState(false)

  const [title, setTitle] = useState('')
  const [genre, setGenre] = useState('')
  const [description, setDescription] = useState('')

  useEffect(() => {
    void fetchStories()
  }, [fetchStories])

  const displayName =
    user?.email.split('@')[0] || 'Storyteller'

  const genres = Array.from(
    new Set(
      stories
        .map((story) => story.genre)
        .filter((value): value is string => Boolean(value))
    )
  ).sort()

  const filteredStories = stories.filter((story) => {
    const query = search.trim().toLowerCase()

    const searchableText = [
      story.title,
      story.genre,
      story.description,
    ].join(' ').toLowerCase()

    const matchesSearch = searchableText.includes(query)

    const matchesGenre =
      !genreFilter || story.genre === genreFilter

    return matchesSearch && matchesGenre
  })

  const latestStory = [...stories].sort(
    (a, b) =>
      new Date(b.updated_at).getTime() -
      new Date(a.updated_at).getTime()
  )[0]

  const statistics = [
    {
      label: 'Total stories',
      value: String(stories.length),
      icon: LibraryBig,
    },
    {
      label: 'Genres explored',
      value: String(genres.length),
      icon: Layers,
    },
    {
      label: 'Last updated',
      value: latestStory
        ? formatDate(latestStory.updated_at)
        : 'No stories yet',
      icon: Clock,
    },
  ]

  function openModal() {
    clearError()
    setTitle('')
    setGenre('')
    setDescription('')
    setModalOpen(true)
  }

  function closeModal() {
    if (isSubmitting) return

    setModalOpen(false)
    clearError()
  }

  async function handleCreateStory(
    event: FormEvent<HTMLFormElement>
  ) {
    event.preventDefault()

    if (!title.trim()) return

    const created = await createStory({
      title: title.trim(),
      genre: genre.trim() || null,
      description: description.trim() || null,
    })

    if (created) {
      setModalOpen(false)
      setTitle('')
      setGenre('')
      setDescription('')
      setSearch('')
      setGenreFilter('')
    }
  }

  return (
    <WorkspaceLayout title="Overview">

      <div className="mx-auto max-w-7xl px-6 py-10 md:px-10">

        <motion.section
          initial={reduceMotion ? false : { opacity: 0, y: 18 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: reduceMotion ? 0 : 0.5 }}
          className="relative overflow-hidden rounded-2xl border border-violet-400/15 bg-gradient-to-br from-[#211632] via-[#15111f] to-[#111119] p-8 md:p-12"
        >

          <div className="pointer-events-none absolute -right-10 -top-20 h-80 w-80 rounded-full bg-violet-600/15 blur-[100px]" />

          <div className="relative">

            <div className="mb-5 flex items-center gap-2 text-xs uppercase tracking-[0.2em] text-violet-300">
              <Sparkles size={15} />
              Your creative universe
            </div>

            <h1
              className="break-words text-4xl font-semibold tracking-tight md:text-6xl"
              style={{
                fontFamily: "'Space Grotesk', sans-serif",
              }}
            >
              Welcome back,
              <br />

              <span className="bg-gradient-to-r from-violet-200 to-indigo-400 bg-clip-text text-transparent">
                {displayName}.
              </span>
            </h1>

            <p className="mt-5 max-w-xl text-sm leading-7 text-zinc-400 md:text-base">
              Every extraordinary universe begins with a
              single idea. Continue your stories or create
              something entirely new.
            </p>

            <button
              type="button"
              onClick={openModal}
              className="mt-8 inline-flex items-center gap-3 rounded-lg bg-violet-200 px-6 py-3 text-sm font-semibold text-[#181020] transition hover:bg-white"
            >
              <Plus size={18} />
              Create a story
            </button>

          </div>

        </motion.section>

        <section className="mt-7 grid gap-4 md:grid-cols-3">

          {statistics.map((stat, index) => {
            const Icon = stat.icon

            return (
              <motion.article
                key={stat.label}
                initial={
                  reduceMotion
                    ? false
                    : { opacity: 0, y: 12 }
                }
                animate={{ opacity: 1, y: 0 }}
                transition={{
                  duration: reduceMotion ? 0 : 0.4,
                  delay: reduceMotion ? 0 : index * 0.08,
                }}
                className="rounded-xl border border-white/[0.07] bg-[#111119] p-6 transition hover:border-violet-400/25"
              >

                <div className="flex items-center justify-between">

                  <span className="text-sm text-zinc-400">
                    {stat.label}
                  </span>

                  <Icon size={19} className="text-violet-300" />

                </div>

                <p className="mt-5 text-2xl font-semibold tracking-tight text-zinc-100">
                  {isLoading ? '...' : error && !stories.length ? '-' : stat.value}
                </p>

              </motion.article>
            )
          })}

        </section>

        <section className="mt-12">

          <div className="flex flex-wrap items-center justify-between gap-4">

            <div>
              <h2
                className="text-3xl font-semibold tracking-tight"
                style={{
                  fontFamily: "'Space Grotesk', sans-serif",
                }}
              >
                Your stories
              </h2>

              <p className="mt-2 text-sm text-zinc-500">
                Explore and manage your fictional worlds.
              </p>
            </div>

            <div className="flex items-center gap-3">

              <button
                type="button"
                onClick={() => void fetchStories()}
                disabled={isLoading || isSubmitting}
                aria-label="Refresh stories"
                className="rounded-lg border border-white/10 p-3 text-zinc-400 hover:text-white disabled:opacity-40"
              >
                <RefreshCw
                  size={17}
                  className={isLoading ? 'animate-spin' : ''}
                />
              </button>

              <button
                type="button"
                onClick={openModal}
                className="flex items-center gap-2 rounded-lg bg-violet-200 px-5 py-3 text-sm font-semibold text-[#181020] hover:bg-white"
              >
                <Plus size={17} />
                New story
              </button>

            </div>

          </div>

          <div className="mt-7 flex flex-wrap gap-3">

            <div className="relative min-w-[200px] flex-1">

              <Search
                size={17}
                className="absolute left-4 top-1/2 -translate-y-1/2 text-zinc-500"
              />

              <input
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="Search your stories..."
                aria-label="Search stories"
                className="w-full rounded-lg border border-white/10 bg-[#111119] py-3 pl-11 pr-4 text-sm outline-none focus:border-violet-400"
              />

            </div>

            <select
              value={genreFilter}
              onChange={(event) =>
                setGenreFilter(event.target.value)
              }
              aria-label="Filter by genre"
              className="rounded-lg border border-white/10 bg-[#111119] px-4 py-3 text-sm text-zinc-300 outline-none"
            >
              <option value="">All genres</option>

              {genres.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}

            </select>

          </div>

          {error && !modalOpen && (
            <div
              role="alert"
              className="mt-6 flex items-center gap-3 rounded-xl border border-red-500/20 bg-red-500/10 p-4 text-sm text-red-300"
            >
              <AlertCircle size={18} />
              {error}
            </div>
          )}

          {isLoading ? (
            <div className="flex items-center justify-center gap-3 py-24 text-sm text-zinc-400">

              <LoaderCircle
                size={23}
                className="animate-spin text-violet-300"
              />

              Loading your worlds...

            </div>
          ) : filteredStories.length === 0 && !error ? (
            <div className="mt-7 rounded-2xl border border-dashed border-violet-400/20 bg-[#111119] px-6 py-20 text-center">

              <BookOpen
                size={42}
                className="mx-auto text-violet-300"
              />

              <h3 className="mt-6 text-xl font-medium">
                {stories.length === 0
                  ? 'Your next universe awaits.'
                  : 'No matching stories.'}
              </h3>

              <p className="mt-3 text-sm text-zinc-500">
                {stories.length === 0
                  ? 'Create your first story to begin.'
                  : 'Try a different search or genre.'}
              </p>

              {stories.length === 0 && (
                <button
                  onClick={openModal}
                  className="mt-6 rounded-lg bg-violet-400/10 px-5 py-3 text-sm text-violet-300 hover:bg-violet-400/20"
                >
                  Create your first story
                </button>
              )}

            </div>
          ) : (
            <div className="mt-7 grid gap-5 sm:grid-cols-2 xl:grid-cols-3">

              {filteredStories.map((story, index) => (
                <motion.article
                  key={story.story_id}
                  initial={
                    reduceMotion
                      ? false
                      : { opacity: 0, y: 15 }
                  }
                  animate={{ opacity: 1, y: 0 }}
                  transition={{
                    duration: reduceMotion ? 0 : 0.4,
                    delay: reduceMotion
                      ? 0
                      : Math.min(index * 0.06, 0.4),
                  }}
                  whileHover={
                    reduceMotion ? undefined : { y: -5 }
                  }
                  className="group overflow-hidden rounded-2xl border border-white/[0.08] bg-[#111119] transition hover:border-violet-400/40"
                >

                  <div
                    className={`relative flex h-40 items-center justify-center overflow-hidden bg-gradient-to-br ${getStoryPalette(
                      story.genre || story.title
                    )}`}
                  >

                    <div className="absolute h-28 w-28 rotate-12 rounded-3xl border border-white/10" />

                    <div className="absolute h-36 w-36 -rotate-12 rounded-3xl border border-white/5" />

                    <BookOpen
                      size={50}
                      strokeWidth={1}
                      className="relative text-white/60 transition duration-500 group-hover:scale-110"
                    />

                    {story.genre && (
                      <span className="absolute left-4 top-4 rounded-full border border-white/10 bg-black/20 px-3 py-1 text-xs text-violet-100 backdrop-blur-md">
                        {story.genre}
                      </span>
                    )}

                  </div>

                  <div className="p-6">

                    <h3 className="break-words text-xl font-semibold">
                      {story.title}
                    </h3>

                    <p className="mt-3 min-h-12 line-clamp-2 text-sm leading-6 text-zinc-400">
                      {story.description || 'No description added.'}
                    </p>

                    <div className="mt-6 flex items-center justify-between gap-3 border-t border-white/5 pt-4">

                      <div className="flex items-center gap-2 text-xs text-zinc-500">
                        <Clock size={13} />
                        {formatDate(story.updated_at)}
                      </div>

                      <span className="flex items-center gap-1 text-xs text-zinc-500">
                        Editor coming next
                        <ArrowUpRight size={14} />
                      </span>

                    </div>

                  </div>

                </motion.article>
              ))}

            </div>
          )}

        </section>

      </div>

      <AnimatePresence>

        {modalOpen && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-5">

            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={closeModal}
              className="absolute inset-0 bg-black/75 backdrop-blur-md"
            />

            <motion.section
              role="dialog"
              aria-modal="true"
              aria-labelledby="create-story-heading"
              initial={
                reduceMotion
                  ? { opacity: 1 }
                  : { opacity: 0, scale: 0.96, y: 15 }
              }
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="relative max-h-[90dvh] w-full max-w-lg overflow-y-auto rounded-2xl border border-violet-400/20 bg-[#15121e] p-7 shadow-2xl"
            >

              <div className="flex items-center justify-between">

                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-violet-400/10 text-violet-300">
                  <BookOpen size={24} />
                </div>

                <button
                  type="button"
                  onClick={closeModal}
                  disabled={isSubmitting}
                  aria-label="Close dialog"
                  className="rounded-lg p-2 text-zinc-400 hover:bg-white/5 hover:text-white"
                >
                  <X size={20} />
                </button>

              </div>

              <h2
                id="create-story-heading"
                className="mt-6 text-3xl font-semibold"
                style={{
                  fontFamily: "'Space Grotesk', sans-serif",
                }}
              >
                Begin a new story.
              </h2>

              <p className="mt-3 text-sm text-zinc-400">
                Give your fictional universe an identity.
              </p>

              <form
                onSubmit={handleCreateStory}
                className="mt-7 space-y-5"
              >

                {error && (
                  <div
                    role="alert"
                    className="rounded-lg border border-red-500/20 bg-red-500/10 p-3 text-sm text-red-300"
                  >
                    {error}
                  </div>
                )}

                <div>

                  <label
                    htmlFor="story-title"
                    className="mb-2 block text-sm text-zinc-300"
                  >
                    Story title
                  </label>

                  <input
                    id="story-title"
                    value={title}
                    onChange={(event) => setTitle(event.target.value)}
                    placeholder="Enter your story title"
                    required
                    disabled={isSubmitting}
                    className="w-full rounded-lg border border-white/10 bg-[#0f0e15] px-4 py-3 text-sm outline-none focus:border-violet-400"
                  />

                </div>

                <div>

                  <label
                    htmlFor="story-genre"
                    className="mb-2 block text-sm text-zinc-300"
                  >
                    Genre (optional)
                  </label>

                  <input
                    id="story-genre"
                    value={genre}
                    onChange={(event) => setGenre(event.target.value)}
                    placeholder="Fantasy, Mystery, Science Fiction..."
                    disabled={isSubmitting}
                    className="w-full rounded-lg border border-white/10 bg-[#0f0e15] px-4 py-3 text-sm outline-none focus:border-violet-400"
                  />

                </div>

                <div>

                  <label
                    htmlFor="story-description"
                    className="mb-2 block text-sm text-zinc-300"
                  >
                    Description (optional)
                  </label>

                  <textarea
                    id="story-description"
                    value={description}
                    onChange={(event) =>
                      setDescription(event.target.value)
                    }
                    rows={4}
                    placeholder="What is your world about?"
                    disabled={isSubmitting}
                    className="w-full resize-y rounded-lg border border-white/10 bg-[#0f0e15] px-4 py-3 text-sm outline-none focus:border-violet-400"
                  />

                </div>

                <button
                  type="submit"
                  disabled={isSubmitting || !title.trim()}
                  className="flex w-full items-center justify-center gap-2 rounded-lg bg-violet-200 px-5 py-4 text-sm font-semibold text-[#181020] hover:bg-white disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {isSubmitting ? (
                    <>
                      <LoaderCircle
                        size={18}
                        className="animate-spin"
                      />
                      Creating story...
                    </>
                  ) : (
                    <>
                      <Plus size={18} />
                      Create story
                    </>
                  )}
                </button>

              </form>

            </motion.section>

          </div>
        )}

      </AnimatePresence>

    </WorkspaceLayout>
  )
}
