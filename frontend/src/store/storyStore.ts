import { create } from 'zustand'
import axios from 'axios'

import { storyService } from '../api/stories'

import type {
  Story,
  CreateStoryRequest,
  UpdateStoryRequest,
} from '../api/stories'

interface StoryState {
  stories: Story[]
  selectedStory: Story | null

  isLoading: boolean
  isSubmitting: boolean
  error: string | null

  fetchStories: () => Promise<void>

  fetchStory: (
    storyId: string
  ) => Promise<Story | null>

  createStory: (
    data: CreateStoryRequest
  ) => Promise<Story | null>

  updateStory: (
    storyId: string,
    data: UpdateStoryRequest
  ) => Promise<Story | null>

  deleteStory: (
    storyId: string
  ) => Promise<boolean>

  setSelectedStory: (
    story: Story | null
  ) => void

  clearError: () => void

  reset: () => void
}

function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail

    if (typeof detail === 'string') {
      return detail
    }

    switch (error.response?.status) {
      case 401:
        return 'Your session has expired. Please sign in again.'

      case 403:
        return 'You do not have permission to access this story.'

      case 404:
        return 'Story not found.'

      case 422:
        return 'Please check the story information.'

      case 500:
        return 'A server error occurred. Please try again.'
    }

    if (!error.response) {
      return 'Unable to connect to the backend.'
    }
  }

  return 'Something went wrong. Please try again.'
}

let storeGeneration = 0

export const useStoryStore = create<StoryState>((set, get) => ({
  stories: [],
  selectedStory: null,

  isLoading: false,
  isSubmitting: false,
  error: null,

  fetchStories: async () => {
    const generation = storeGeneration

    set({
      isLoading: true,
      error: null,
    })

    try {
      const stories = await storyService.getStories()

      if (generation !== storeGeneration) return

      if (!Array.isArray(stories)) {
        throw new Error('Invalid story list response')
      }

      set({
        stories,
        isLoading: false,
      })
    } catch (error) {
      if (generation !== storeGeneration) return

      set({
        isLoading: false,
        error: getErrorMessage(error),
      })
    }
  },

  fetchStory: async (storyId) => {
    const generation = storeGeneration

    set({
      isLoading: true,
      error: null,
      selectedStory: null,
    })

    try {
      const story = await storyService.getStory(storyId)

      if (generation !== storeGeneration) return null

      set({
        selectedStory: story,
        isLoading: false,
      })

      return story
    } catch (error) {
      if (generation !== storeGeneration) return null

      set({
        isLoading: false,
        error: getErrorMessage(error),
      })

      return null
    }
  },

  createStory: async (data) => {
    if (get().isSubmitting) return null

    const generation = storeGeneration

    set({
      isSubmitting: true,
      error: null,
    })

    try {
      const story = await storyService.createStory(data)

      if (generation !== storeGeneration) return null

      set((state) => ({
        stories: [
          story,
          ...state.stories.filter(
            (item) => item.story_id !== story.story_id
          ),
        ],
        isSubmitting: false,
      }))

      return story
    } catch (error) {
      if (generation !== storeGeneration) return null

      set({
        isSubmitting: false,
        error: getErrorMessage(error),
      })

      return null
    }
  },

  updateStory: async (storyId, data) => {
    if (get().isSubmitting) return null

    const generation = storeGeneration

    set({
      isSubmitting: true,
      error: null,
    })

    try {
      const updatedStory = await storyService.updateStory(
        storyId,
        data
      )

      if (generation !== storeGeneration) return null

      set((state) => ({
        stories: state.stories.map((story) =>
          story.story_id === storyId
            ? updatedStory
            : story
        ),

        selectedStory:
          state.selectedStory?.story_id === storyId
            ? updatedStory
            : state.selectedStory,

        isSubmitting: false,
      }))

      return updatedStory
    } catch (error) {
      if (generation !== storeGeneration) return null

      set({
        isSubmitting: false,
        error: getErrorMessage(error),
      })

      return null
    }
  },

  deleteStory: async (storyId) => {
    if (get().isSubmitting) return false

    const generation = storeGeneration

    set({
      isSubmitting: true,
      error: null,
    })

    try {
      await storyService.deleteStory(storyId)

      if (generation !== storeGeneration) return false

      set((state) => ({
        stories: state.stories.filter(
          (story) => story.story_id !== storyId
        ),

        selectedStory:
          state.selectedStory?.story_id === storyId
            ? null
            : state.selectedStory,

        isSubmitting: false,
      }))

      return true
    } catch (error) {
      if (generation !== storeGeneration) return false

      set({
        isSubmitting: false,
        error: getErrorMessage(error),
      })

      return false
    }
  },

  setSelectedStory: (story) => {
    set({ selectedStory: story })
  },

  clearError: () => {
    set({ error: null })
  },

  reset: () => {
    storeGeneration += 1

    set({
      stories: [],
      selectedStory: null,
      isLoading: false,
      isSubmitting: false,
      error: null,
    })
  },
}))
