import { Sparkles, BookOpen } from 'lucide-react'
import { motion } from 'framer-motion'

function App() {
  return (
    <main className="min-h-screen flex items-center justify-center bg-[#09090b] px-6">

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.7 }}
        className="text-center"
      >

        <div className="mx-auto mb-8 flex h-20 w-20 items-center justify-center rounded-3xl border border-violet-500/30 bg-violet-500/10">
          <BookOpen size={36} className="text-violet-400" />
        </div>

        <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-violet-500/20 bg-violet-500/10 px-4 py-2 text-sm text-violet-300">
          <Sparkles size={14} />
          AI-Powered Story Intelligence
        </div>

        <h1 className="text-6xl font-bold tracking-tight md:text-8xl">
          PLOT<span className="text-violet-500">LINE</span>
        </h1>

        <p className="mt-6 text-lg text-zinc-400">
          Imagine it. Write it. Visualize it. Explore it.
        </p>

        <div className="mt-10 inline-flex items-center gap-3 rounded-xl border border-zinc-800 bg-zinc-900 px-6 py-4">
          <span className="h-2 w-2 animate-pulse rounded-full bg-emerald-400" />
          <span className="text-sm text-zinc-300">
            Frontend initialized successfully
          </span>
        </div>

      </motion.div>

    </main>
  )
}

export default App