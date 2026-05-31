import api from './api/client';
import { API_ENDPOINTS, API_URL } from '../config';
import type { LoginRequest, RegisterRequest, AuthResponse, User, AuthTokens } from '../types/api';

export const authService = {
  async login(credentials: LoginRequest): Promise<AuthResponse> {
    const response = await api.post<AuthResponse>(API_ENDPOINTS.auth.login, credentials);
    return response.data;
  },

  async register(data: RegisterRequest): Promise<AuthResponse> {
    const response = await api.post<AuthResponse>(API_ENDPOINTS.auth.register, data);
    return response.data;
  },

  async logout(): Promise<void> {
    try {
      await api.post(API_ENDPOINTS.auth.logout);
    } finally {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
    }
  },

  async getCurrentUser(): Promise<User> {
    const response = await api.get<{ success: boolean; data: { user: User } }>(API_ENDPOINTS.auth.me);
    return response.data.data.user;
  },

  async refreshToken(refresh: string): Promise<AuthTokens> {
    const response = await api.post<{ access: string }>(API_ENDPOINTS.auth.refresh, { refresh });
    return {
      access: response.data.access,
      refresh,
    };
  },

  setTokens(tokens: AuthTokens): void {
    localStorage.setItem('access_token', tokens.access);
    localStorage.setItem('refresh_token', tokens.refresh);
  },

  getAccessToken(): string | null {
    return localStorage.getItem('access_token');
  },

  isAuthenticated(): boolean {
    return !!localStorage.getItem('access_token');
  },
};

export default authService;