import { useRef } from 'react'
import type { ReactNode, PointerEvent } from 'react'

import {
  motion,
  useMotionValue,
  useSpring,
  useReducedMotion,
  useScroll,
  useTransform,
} from 'framer-motion'

interface FeatureCard3DProps {
  icon: ReactNode
  number: string
  title: string
  description: string
  index: number
}

export default function FeatureCard3D({
  icon,
  number,
  title,
  description,
  index,
}: FeatureCard3DProps) {
  const cardRef = useRef<HTMLDivElement>(null)
  const reduceMotion = useReducedMotion()

  const mouseX = useMotionValue(0)
  const mouseY = useMotionValue(0)

  const rotateX = useSpring(mouseY, {
    stiffness: 180,
    damping: 22,
  })

  const rotateY = useSpring(mouseX, {
    stiffness: 180,
    damping: 22,
  })

  const spotlightX = useMotionValue('50%')
  const spotlightY = useMotionValue('50%')

  const spotlight = useTransform(
    [spotlightX, spotlightY],
    ([x, y]) =>
      `radial-gradient(350px circle at ${x} ${y}, rgba(167, 139, 250, 0.16), transparent 75%)`
  )

  const { scrollYProgress } = useScroll({
    target: cardRef,
    offset: ['start end', 'center center'],
  })

  const scrollRotation = useTransform(
    scrollYProgress,
    [0, 1],
    [35, 0]
  )

  const scrollScale = useTransform(
    scrollYProgress,
    [0, 1],
    [0.88, 1]
  )

  const scrollOpacity = useTransform(
    scrollYProgress,
    [0, 0.6, 1],
    [0.3, 0.9, 1]
  )

  function handlePointerMove(
    event: PointerEvent<HTMLDivElement>
  ) {
    if (reduceMotion || event.pointerType === 'touch') {
      return
    }

    const rect = event.currentTarget.getBoundingClientRect()

    const x = (event.clientX - rect.left) / rect.width
    const y = (event.clientY - rect.top) / rect.height

    mouseX.set((x - 0.5) * 24)
    mouseY.set((0.5 - y) * 24)

    spotlightX.set(`${x * 100}%`)
    spotlightY.set(`${y * 100}%`)
  }

  function handlePointerLeave() {
    mouseX.set(0)
    mouseY.set(0)

    spotlightX.set('50%')
    spotlightY.set('50%')
  }

  return (
    <div
      ref={cardRef}
      className="feature-3d-scene"
    >
      <motion.div
        className="feature-3d-reveal"
        style={{
          rotateX: reduceMotion ? 0 : scrollRotation,
          scale: reduceMotion ? 1 : scrollScale,
          opacity: reduceMotion ? 1 : scrollOpacity,
        }}
      >
        <motion.div
          className="feature-3d-card"
          onPointerMove={handlePointerMove}
          onPointerLeave={handlePointerLeave}
          style={{
            rotateX: reduceMotion ? 0 : rotateX,
            rotateY: reduceMotion ? 0 : rotateY,
          }}
          whileHover={
            reduceMotion ? undefined : { y: -7 }
          }
        >
          <motion.div
            className="feature-3d-spotlight"
            style={{ background: spotlight }}
          />

          <span className="feature-3d-number">
            {number}
          </span>

          <motion.div
            className="feature-3d-icon-stage"
            initial={
              reduceMotion
                ? false
                : { opacity: 0, scale: 0.5, rotateY: -45 }
            }
            whileInView={{
              opacity: 1,
              scale: 1,
              rotateY: 0,
            }}
            viewport={{ once: true, amount: 0.25 }}
            transition={{
              duration: reduceMotion ? 0 : 0.7,
              delay: reduceMotion ? 0 : index * 0.08,
            }}
          >
            <motion.div
              className="feature-3d-icon"
              animate={
                reduceMotion
                  ? {}
                  : {
                      y: [0, -8, 0],
                      rotateY: [-12, 12, -12],
                      rotateX: [8, -8, 8],
                    }
              }
              transition={{
                duration: 4.5,
                delay: index * 0.2,
                repeat: reduceMotion ? 0 : Infinity,
                ease: 'easeInOut',
              }}
            >
              {icon}
            </motion.div>
          </motion.div>

          <div className="feature-3d-content">
            <h3>{title}</h3>
            <p>{description}</p>
          </div>

          <div className="feature-3d-bottom-line" />

        </motion.div>
      </motion.div>
    </div>
  )
}
