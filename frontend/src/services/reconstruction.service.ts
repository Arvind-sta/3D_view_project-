import api from './api/client';
import { API_ENDPOINTS } from '../config';
import type { ReconstructionModel, ReconstructionStatus } from '../types/api';

export const reconstructionService = {
  async start(projectId: string): Promise<ReconstructionModel> {
    const response = await api.post<{ success: boolean; data: ReconstructionModel }>(
      API_ENDPOINTS.reconstruction.start,
      { project_id: projectId }
    );
    return response.data.data;
  },

  async getStatus(modelId: string): Promise<ReconstructionStatus> {
    const response = await api.get<{ success: boolean; data: ReconstructionStatus }>(
      API_ENDPOINTS.reconstruction.status(modelId)
    );
    return response.data.data;
  },

  async cancel(modelId: string): Promise<void> {
    await api.post(API_ENDPOINTS.reconstruction.cancel(modelId));
  },

  async getModel(modelId: string): Promise<ReconstructionModel> {
    const response = await api.get<{ success: boolean; data: ReconstructionModel }>(
      `/api/reconstruction/models/${modelId}/`
    );
    return response.data.data;
  },

  async listModels(): Promise<ReconstructionModel[]> {
    const response = await api.get<{ success: boolean; data: { models: ReconstructionModel[] } }>(
      '/api/reconstruction/models/'
    );
    return response.data.data?.models || [];
  },

  async downloadModel(modelId: string, format: 'obj' | 'gltf' | 'ply'): Promise<Blob> {
    const response = await api.get(API_ENDPOINTS.reconstruction.download(modelId), {
      params: { format },
      responseType: 'blob',
    });
    return response.data;
  },
};

export default reconstructionService;