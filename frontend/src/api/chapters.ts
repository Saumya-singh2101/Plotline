import api from './client'

export interface Chapter {
  chapter_id: string
  story_id: string
  chapter_number: number
  title: string
  content: string
  created_at: string
  updated_at: string
}

export interface CreateChapterRequest {
  chapter_number: number
  title: string
  content: string
}

export interface UpdateChapterRequest {
  chapter_number?: number
  title?: string
  content?: string
}

export interface ChapterRevision {
  revision_id: string
  chapter_id: string
  content: string
  created_at: string
}

export const chapterService = {
  async getChapters(storyId: string): Promise<Chapter[]> {
    const response = await api.get<Chapter[]>(
      `/stories/${storyId}/chapters`
    )

    return response.data
  },

  async getChapter(chapterId: string): Promise<Chapter> {
    const response = await api.get<Chapter>(
      `/chapters/${chapterId}`
    )

    return response.data
  },

  async createChapter(
    storyId: string,
    data: CreateChapterRequest
  ): Promise<Chapter> {
    const response = await api.post<Chapter>(
      `/stories/${storyId}/chapters`,
      data
    )

    return response.data
  },

  async updateChapter(
    chapterId: string,
    data: UpdateChapterRequest
  ): Promise<Chapter> {
    const response = await api.patch<Chapter>(
      `/chapters/${chapterId}`,
      data
    )

    return response.data
  },

  async deleteChapter(chapterId: string): Promise<void> {
    await api.delete(`/chapters/${chapterId}`)
  },

  async getRevisions(
    chapterId: string
  ): Promise<ChapterRevision[]> {
    const response = await api.get<ChapterRevision[]>(
      `/chapters/${chapterId}/revisions`
    )

    return response.data
  },
}
