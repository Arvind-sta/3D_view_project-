// User types
export interface User {
  id: string;
  username: string;
  email: string;
  first_name?: string;
  last_name?: string;
  date_joined: string;
  last_login?: string;
}

export interface AuthTokens {
  access: string;
  refresh: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface RegisterRequest {
  username: string;
  email: string;
  password: string;
  password_confirm: string;
}

export interface AuthResponse {
  success: boolean;
  data?: {
    user: User;
    tokens: AuthTokens;
  };
  error?: {
    code: string;
    message: string;
  };
}

// Project types
export interface Project {
  id: string;
  name: string;
  description?: string;
  status: 'draft' | 'processing' | 'completed' | 'failed';
  user: string;
  created_at: string;
  updated_at: string;
  image_count?: number;
}

export interface ProjectImage {
  id: string;
  project: string;
  file: string;
  thumbnail?: string;
  angle?: string;
  width?: number;
  height?: number;
  file_size?: number;
  uploaded_at: string;
}

export interface CreateProjectRequest {
  name: string;
  description?: string;
}

export interface UploadResponse {
  success: boolean;
  data?: {
    project: Project;
    images: ProjectImage[];
  };
  message?: string;
}

// Model types
export interface ReconstructionModel {
  id: string;
  project: string;
  user: string;
  name: string;
  status: 'pending' | 'processing' | 'done' | 'failed';
  progress: number;
  obj_file?: string;
  gltf_file?: string;
  ply_file?: string;
  thumbnail?: string;
  texture_files?: string[];
  vertex_count?: number;
  face_count?: number;
  created_at: string;
  completed_at?: string;
  error_message?: string;
}

export interface ReconstructionStatus {
  id: string;
  status: 'pending' | 'processing' | 'done' | 'failed';
  progress: number;
  stage?: string;
  error_message?: string;
  model?: ReconstructionModel;
}

// API Response types
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  message?: string;
  error?: {
    code: string;
    message: string;
    details?: Record<string, string[]>;
  };
  pagination?: {
    page: number;
    page_size: number;
    total_pages: number;
    total_items: number;
  };
}