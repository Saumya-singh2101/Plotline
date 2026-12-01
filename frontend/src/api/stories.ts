import api from './client'

export interface Story {
  story_id: string
  user_id: string
  title: string
  genre: string | null
  description: string | null
  created_at: string
  updated_at: string
}

export interface CreateStoryRequest {
  title: string
  genre?: string | null
  description?: string | null
}

export interface UpdateStoryRequest {
  title?: string
  genre?: string | null
  description?: string | null
}

export const storyService = {
  async getStories(): Promise<Story[]> {
    const response = await api.get<Story[]>('/stories')
    return response.data
  },

  async getStory(storyId: string): Promise<Story> {
    const response = await api.get<Story>(
      `/stories/${storyId}`
    )

    return response.data
  },

  async createStory(
    data: CreateStoryRequest
  ): Promise<Story> {
    const response = await api.post<Story>(
      '/stories',
      data
    )

    return response.data
  },

  async updateStory(
    storyId: string,
    data: UpdateStoryRequest
  ): Promise<Story> {
    const response = await api.patch<Story>(
      `/stories/${storyId}`,
      data
    )

    return response.data
  },

  async deleteStory(storyId: string): Promise<void> {
    await api.delete(`/stories/${storyId}`)
  },
}

