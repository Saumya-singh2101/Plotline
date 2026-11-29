import api from './client'

export interface LoginRequest {
  email: string
  password: string
}

export interface RegisterRequest {
  email: string
  password: string
}

export interface AuthResponse {
  access_token: string
  refresh_token?: string
  token_type?: string
}

export interface User {
  user_id: string
  email: string
}

export const authService = {
  async login(credentials: LoginRequest): Promise<AuthResponse> {
    const response = await api.post<AuthResponse>(
      '/auth/login',
      credentials
    )

    return response.data
  },

  async register(credentials: RegisterRequest): Promise<unknown> {
    const response = await api.post(
      '/auth/register',
      credentials
    )

    return response.data
  },

  async getCurrentUser(): Promise<User> {
    const response = await api.get<User>('/auth/me')

    return response.data
  },
}