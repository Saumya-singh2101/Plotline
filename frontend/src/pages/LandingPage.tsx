import {
  ArrowUpRight,
  ArrowRight,
  BookOpen,
  Feather,
  Network,
  BrainCircuit,
  Layers,
  Sparkles,
  Fingerprint,
} from 'lucide-react'

import { motion } from 'framer-motion'

const features = [
  {
    icon: Feather,
    number: '01',
    title: 'Write without limits.',
    description:
      'A dedicated creative workspace for your stories, chapters and evolving fictional worlds.',
  },
  {
    icon: Network,
    number: '02',
    title: 'See the connections.',
    description:
      'Transform your narrative into an interactive knowledge graph of characters, places and relationships.',
  },
  {
    icon: BrainCircuit,
    number: '03',
    title: 'Discover hidden intelligence.',
    description:
      'Extract character traits, relationships and narrative facts through AI-powered analysis.',
  },
  {
    icon: Layers,
    number: '04',
    title: 'Preserve every version.',
    description:
      'Track chapter revisions and retain the original evidence behind extracted story information.',
  },
  {
    icon: Fingerprint,
    number: '05',
    title: 'Understand your characters.',
    description:
      'Explore personalities, motivations, appearances and identities beyond the written page.',
  },
  {
    icon: Sparkles,
    number: '06',
    title: 'Build richer universes.',
    description:
      'Give your imagination a structured foundation without sacrificing creative freedom.',
  },
]

const graphNodes = [
  { x: 250, y: 230, r: 44, label: 'Story' },
  { x: 100, y: 90, r: 31, label: 'Characters' },
  { x: 400, y: 85, r: 30, label: 'World' },
  { x: 440, y: 300, r: 28, label: 'Factions' },
  { x: 65, y: 310, r: 29, label: 'Locations' },
  { x: 250, y: 405, r: 27, label: 'Facts' },
  { x: 240, y: 45, r: 8, label: '' },
  { x: 460, y: 170, r: 7, label: '' },
  { x: 125, y: 410, r: 6, label: '' },
  { x: 30, y: 195, r: 7, label: '' },
]

const graphEdges = [
  [0, 1], [0, 2], [0, 3], [0, 4], [0, 5],
  [1, 6], [2, 6], [2, 7], [3, 7],
  [4, 8], [5, 8], [1, 9], [4, 9],
  [1, 2], [3, 5], [4, 5],
]

function WorldVisualization() {
  return (
    <div className="world-visualization">
      <div className="world-glow" />

      <svg
        viewBox="0 0 500 460"
        className="world-svg"
        role="img"
        aria-label="Conceptual visualization of a connected fictional world"
      >
        <defs>
          <radialGradient id="nodeGradient">
            <stop
              offset="0%"
              stopColor="#b794f6"
              stopOpacity=".22"
            />
            <stop
              offset="100%"
              stopColor="#7c3aed"
              stopOpacity=".03"
            />
          </radialGradient>

          <filter id="nodeGlow">
            <feGaussianBlur stdDeviation="5" />
          </filter>
        </defs>

        {[85, 140, 200].map((radius) => (
          <circle
            key={radius}
            cx="250"
            cy="230"
            r={radius}
            fill="none"
            stroke="#a78bfa"
            strokeOpacity=".08"
            strokeDasharray="4 9"
          />
        ))}

        {graphEdges.map(([source, target], index) => (
          <motion.line
            key={index}
            x1={graphNodes[source].x}
            y1={graphNodes[source].y}
            x2={graphNodes[target].x}
            y2={graphNodes[target].y}
            stroke="#a78bfa"
            strokeWidth="1"
            initial={{ opacity: 0 }}
            animate={{ opacity: [0.12, 0.55, 0.12] }}
            transition={{
              duration: 5,
              repeat: Infinity,
              delay: index * 0.16,
            }}
          />
        ))}

        {graphNodes.map((node, index) => (
          <motion.g
            key={index}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: index * 0.09 }}
          >
            <circle
              cx={node.x}
              cy={node.y}
              r={node.r + 5}
              fill="#8b5cf6"
              opacity=".12"
              filter="url(#nodeGlow)"
            />

            <circle
              cx={node.x}
              cy={node.y}
              r={node.r}
              fill="url(#nodeGradient)"
              stroke="#b49ae9"
              strokeOpacity={index === 0 ? '.9' : '.45'}
            />

            <text
              x={node.x}
              y={node.y + 4}
              textAnchor="middle"
              fill="#ddd6fe"
              fontSize={index === 0 ? '14' : '10'}
            >
              {node.label}
            </text>
          </motion.g>
        ))}
      </svg>

      <div className="visual-caption">
        <span className="status-dot" />
        Narrative intelligence — concept visualization
      </div>
    </div>
  )
}

export default function LandingPage() {
  return (
    <div className="landing-page">

      <header className="landing-nav">
        <a className="brand" href="/">
          <BookOpen size={23} />
          <span>
            plotline<span className="accent">.</span>
          </span>
        </a>

        <nav className="nav-links">
          <a href="#features">Capabilities</a>
          <a href="#technology">Technology</a>
        </nav>

        <div className="nav-actions">
          <a className="secondary-link" href="/login">
            Sign in
          </a>

          <a
            className="primary-button small-button"
            href="/register"
          >
            Get started
            <ArrowUpRight size={15} />
          </a>
        </div>
      </header>

      <main>

        <section className="hero-section">

          <motion.div
            className="hero-copy"
            initial={{ opacity: 0, y: 24 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
          >
            <div className="eyebrow">
              <Sparkles size={14} />
              Intelligence meets imagination
            </div>

            <h1>
              Every story.
              <br />
              An entire
              <br />
              <em>universe.</em>
            </h1>

            <p className="hero-description">
              Write beyond the page. Discover the characters,
              connections and extraordinary worlds hidden
              within your imagination.
            </p>

            <div className="hero-actions">
              <a className="primary-button" href="/register">
                Begin your story
                <ArrowUpRight size={18} />
              </a>

              <a className="outline-button" href="#features">
                Explore capabilities
                <ArrowRight size={17} />
              </a>
            </div>

            <div className="hero-note">
              Built for writers, storytellers and worldbuilders.
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, scale: 0.94 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 1 }}
          >
            <WorldVisualization />
          </motion.div>

        </section>

        <section
          id="technology"
          className="technology-strip"
        >
          <p>Powered by an intelligent architecture</p>

          <div className="technology-names">
            <span>FastAPI</span>
            <span>LangGraph</span>
            <span>Neo4j</span>
            <span>PostgreSQL</span>
            <span>Groq</span>
          </div>
        </section>

        <section
          id="features"
          className="features-section"
        >
          <div className="eyebrow">
            Beyond the ordinary editor
          </div>

          <h2>
            Your imagination.
            <br />
            <em>Unfolded.</em>
          </h2>

          <p className="section-description">
            A creative workspace designed to understand your
            fictional universe, not just store your words.
          </p>

          <div className="feature-grid">
            {features.map((feature) => {
              const Icon = feature.icon

              return (
                <article
                  className="feature-card"
                  key={feature.number}
                >
                  <div className="feature-top">
                    <Icon
                      size={25}
                      strokeWidth={1.5}
                    />
                    <span>{feature.number}</span>
                  </div>

                  <h3>{feature.title}</h3>
                  <p>{feature.description}</p>
                </article>
              )
            })}
          </div>
        </section>

        <section className="closing-section">
          <div className="eyebrow">
            Your next world awaits
          </div>

          <h2>
            Make imagination <em>tangible.</em>
          </h2>

          <p>
            Imagine it. Write it. Visualize it. Explore it.
          </p>

          <a className="primary-button" href="/register">
            Enter Plotline
            <ArrowUpRight size={18} />
          </a>
        </section>

      </main>

      <footer className="landing-footer">
        <a className="brand" href="/">
          <BookOpen size={20} />
          plotline.
        </a>

        <span>
          AI-powered story & world intelligence.
        </span>
      </footer>

    </div>
  )
}