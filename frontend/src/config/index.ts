export const API_URL = import.meta.env.VITE_API_URL || '';
export const WS_URL = import.meta.env.VITE_WS_URL || '';

export const API_ENDPOINTS = {
  auth: {
    login: '/api/auth/login/',
    register: '/api/auth/register/',
    logout: '/api/auth/logout/',
    refresh: '/api/auth/refresh/',
    me: '/api/auth/me/',
  },
  projects: {
    list: '/api/projects/',
    create: '/api/projects/',
    detail: (id: string) => `/api/projects/${id}/`,
    update: (id: string) => `/api/projects/${id}/update/`,
    delete: (id: string) => `/api/projects/${id}/delete/`,
    upload: (id: string) => `/api/projects/${id}/upload/`,
  },
  reconstruction: {
    start: '/api/reconstruction/start/',
    status: (id: string) => `/api/reconstruction/status/${id}/`,
    cancel: (id: string) => `/api/reconstruction/cancel/${id}/`,
    download: (id: string) => `/api/reconstruction/download/${id}/`,
  },
};

export const APP_CONFIG = {
  maxImageSize: 10 * 1024 * 1024, // 10 MB
  allowedImageFormats: ['image/jpeg', 'image/png', 'image/webp'],
  thumbnailSizes: [150, 300, 600],
};