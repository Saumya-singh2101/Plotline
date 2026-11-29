import { create } from 'zustand'
import axios from 'axios'

import { authService } from '../api/auth'
import type { User } from '../api/auth'

import { setAccessToken } from '../api/client'

interface AuthState {
  user: User | null
  accessToken: string | null

  isAuthenticated: boolean
  isLoading: boolean
  error: string | null

  login: (email: string, password: string) => Promise<boolean>
  register: (email: string, password: string) => Promise<boolean>

  logout: () => void
  clearError: () => void
}

function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail

    if (typeof detail === 'string') {
      return detail
    }

    if (error.response?.status === 422) {
      return 'Please check your email and password.'
    }

    if (error.response?.status === 401) {
      return 'Invalid email or password.'
    }

    if (error.response?.status === 429) {
      return 'Too many requests. Please try again later.'
    }

    if (!error.response) {
      return 'Unable to connect to the server.'
    }
  }

  return 'Something went wrong. Please try again.'
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  accessToken: null,

  isAuthenticated: false,
  isLoading: false,
  error: null,

  login: async (email, password) => {
    if (get().isLoading) {
      return false
    }

    set({
      isLoading: true,
      error: null,
    })

    try {
      const response = await authService.login({
        email,
        password,
      })

      if (!response.access_token) {
        throw new Error('Access token missing')
      }

      setAccessToken(response.access_token)

      const user = await authService.getCurrentUser()

      set({
        user,
        accessToken: response.access_token,
        isAuthenticated: true,
        isLoading: false,
        error: null,
      })

      return true
    } catch (error) {
      setAccessToken(null)

      set({
        user: null,
        accessToken: null,
        isAuthenticated: false,
        isLoading: false,
        error: getErrorMessage(error),
      })

      return false
    }
  },

  register: async (email, password) => {
    if (get().isLoading) {
      return false
    }

    set({
      isLoading: true,
      error: null,
    })

    try {
      await authService.register({
        email,
        password,
      })

      set({
        isLoading: false,
        error: null,
      })

      return true
    } catch (error) {
      set({
        isLoading: false,
        error: getErrorMessage(error),
      })

      return false
    }
  },

  logout: () => {
    setAccessToken(null)

    set({
      user: null,
      accessToken: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,
    })
  },

  clearError: () => {
    set({ error: null })
  },
}))