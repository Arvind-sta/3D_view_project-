import { create } from 'zustand';
import projectService from '../services/project.service';
import type { Project, ProjectImage, CreateProjectRequest, ReconstructionModel } from '../types/api';

interface ProjectState {
  projects: Project[];
  currentProject: Project | null;
  currentImages: ProjectImage[];
  currentModel: ReconstructionModel | null;
  isLoading: boolean;
  error: string | null;
  fetchProjects: () => Promise<void>;
  fetchProject: (id: string) => Promise<void>;
  createProject: (data: CreateProjectRequest) => Promise<Project>;
  updateProject: (id: string, data: Partial<CreateProjectRequest>) => Promise<void>;
  deleteProject: (id: string) => Promise<void>;
  uploadImages: (projectId: string, files: File[]) => Promise<void>;
  fetchProjectModel: (projectId: string) => Promise<void>;
  clearError: () => void;
}

export const useProjectStore = create<ProjectState>((set, get) => ({
  projects: [],
  currentProject: null,
  currentImages: [],
  currentModel: null,
  isLoading: false,
  error: null,

  fetchProjects: async () => {
    set({ isLoading: true, error: null });
    try {
      const projects = await projectService.list();
      set({ projects, isLoading: false });
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Failed to fetch projects';
      set({ error: message, isLoading: false });
    }
  },

  fetchProject: async (id: string) => {
    set({ isLoading: true, error: null });
    try {
      const project = await projectService.get(id);
      // Reset per-project state so images from a previously viewed project
      // don't bleed into this one.
      set((state) => ({
        currentProject: project,
        currentImages: state.currentProject?.id === id ? state.currentImages : [],
        isLoading: false,
      }));
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Failed to fetch project';
      set({ error: message, isLoading: false });
    }
  },

  createProject: async (data: CreateProjectRequest) => {
    set({ isLoading: true, error: null });
    try {
      const project = await projectService.create(data);
      set((state) => ({
        projects: [...state.projects, project],
        currentProject: project,
        isLoading: false,
      }));
      return project;
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Failed to create project';
      set({ error: message, isLoading: false });
      throw error;
    }
  },

  updateProject: async (id: string, data: Partial<CreateProjectRequest>) => {
    set({ isLoading: true, error: null });
    try {
      const project = await projectService.update(id, data);
      set((state) => ({
        projects: state.projects.map((p) => (p.id === id ? project : p)),
        currentProject: state.currentProject?.id === id ? project : state.currentProject,
        isLoading: false,
      }));
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Failed to update project';
      set({ error: message, isLoading: false });
    }
  },

  deleteProject: async (id: string) => {
    set({ isLoading: true, error: null });
    try {
      await projectService.delete(id);
      set((state) => ({
        projects: state.projects.filter((p) => p.id !== id),
        currentProject: state.currentProject?.id === id ? null : state.currentProject,
        isLoading: false,
      }));
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Failed to delete project';
      set({ error: message, isLoading: false });
    }
  },

  uploadImages: async (projectId: string, files: File[]) => {
    set({ isLoading: true, error: null });
    try {
      const images = await projectService.uploadImages(projectId, files);
      set((state) => ({
        currentImages: [...state.currentImages, ...images],
        currentProject: state.currentProject
          ? { ...state.currentProject, image_count: (state.currentProject.image_count || 0) + images.length }
          : state.currentProject,
        isLoading: false,
      }));
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Failed to upload images';
      set({ error: message, isLoading: false });
    }
  },

  fetchProjectModel: async (projectId: string) => {
    set({ isLoading: true, error: null });
    try {
      const model = await projectService.getProjectModel(projectId);
      set({ currentModel: model, isLoading: false });
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Failed to fetch model';
      set({ error: message, isLoading: false });
    }
  },

  clearError: () => set({ error: null }),
}));