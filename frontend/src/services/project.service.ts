import api from './api/client';
import { API_ENDPOINTS } from '../config';
import type { Project, CreateProjectRequest, ProjectImage, ReconstructionModel } from '../types/api';

export const projectService = {
  async list(): Promise<Project[]> {
    const response = await api.get<{ success: boolean; data: { projects: Project[] } }>(API_ENDPOINTS.projects.list);
    return response.data.data?.projects || [];
  },

  async get(id: string): Promise<Project> {
    const response = await api.get<{ success: boolean; data: Project }>(API_ENDPOINTS.projects.detail(id));
    return response.data.data;
  },

  async create(data: CreateProjectRequest): Promise<Project> {
    const response = await api.post<{ success: boolean; data: { id: string; name: string; description: string; status: string; image_count: number; created_at: string; updated_at?: string } }>(API_ENDPOINTS.projects.create, data);
    return response.data.data as unknown as Project;
  },

  async update(id: string, data: Partial<CreateProjectRequest>): Promise<Project> {
    const response = await api.put<{ success: boolean; data: Project }>(API_ENDPOINTS.projects.update(id), data);
    return response.data.data;
  },

  async delete(id: string): Promise<void> {
    await api.delete(API_ENDPOINTS.projects.delete(id));
  },

  async uploadImages(projectId: string, files: File[]): Promise<ProjectImage[]> {
    const formData = new FormData();
    files.forEach((file) => {
      formData.append('files', file);
    });

    const response = await api.post<{ success: boolean; data: { images: ProjectImage[] } }>(
      API_ENDPOINTS.projects.upload(projectId),
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );
    return response.data.data.images;
  },

  async getProjectImages(projectId: string): Promise<ProjectImage[]> {
    const project = await this.get(projectId);
    // Images would be included in the project detail response
    return [];
  },

  async getProjectModel(projectId: string): Promise<ReconstructionModel | null> {
    const response = await api.get<{ success: boolean; data: ReconstructionModel | null }>(
      `/api/reconstruction/model/${projectId}/`
    );
    return response.data.data;
  },
};

export default projectService;