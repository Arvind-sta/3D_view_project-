import React, { useEffect, useMemo, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { FiPlus, FiBox, FiImage, FiCheckCircle, FiLoader, FiArrowRight } from 'react-icons/fi';
import { useProjectStore } from '../stores/project.store';
import Button from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import Input, { Textarea } from '../components/ui/Input';
import Modal from '../components/ui/Modal';
import { Badge, statusTone } from '../components/ui/Badge';
import { SkeletonCard } from '../components/ui/Skeleton';
import AppHeader from '../components/layout/AppHeader';
import { toast } from '../stores/toast.store';
import type { CreateProjectRequest } from '../types/api';

const DashboardPage: React.FC = () => {
  const navigate = useNavigate();
  const { projects, isLoading, fetchProjects, createProject, deleteProject } = useProjectStore();
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [creating, setCreating] = useState(false);
  const [newProject, setNewProject] = useState<CreateProjectRequest>({ name: '', description: '' });

  useEffect(() => {
    fetchProjects();
  }, [fetchProjects]);

  const stats = useMemo(() => {
    const completed = projects.filter((p) => p.status === 'completed').length;
    const processing = projects.filter((p) => p.status === 'processing').length;
    const images = projects.reduce((sum, p) => sum + (p.image_count || 0), 0);
    return { total: projects.length, completed, processing, images };
  }, [projects]);

  const handleCreateProject = async () => {
    if (!newProject.name.trim()) return;
    setCreating(true);
    try {
      const project = await createProject(newProject);
      setShowCreateModal(false);
      setNewProject({ name: '', description: '' });
      toast.success('Project created', 'Now upload photos or a video.');
      navigate(`/project/${project.id}/upload`);
    } catch {
      toast.error('Could not create project', 'Please try again.');
    } finally {
      setCreating(false);
    }
  };

  const handleDeleteProject = async (id: string, name: string, e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (!confirm(`Delete "${name}"? This can't be undone.`)) return;
    await deleteProject(id);
    toast.success('Project deleted');
  };

  const statCards = [
    { label: 'Projects', value: stats.total, icon: <FiBox />, tone: 'text-brand-600 bg-brand-50' },
    { label: 'Completed', value: stats.completed, icon: <FiCheckCircle />, tone: 'text-emerald-600 bg-emerald-50' },
    { label: 'Processing', value: stats.processing, icon: <FiLoader />, tone: 'text-sky-600 bg-sky-50' },
    { label: 'Images', value: stats.images, icon: <FiImage />, tone: 'text-violet-600 bg-violet-50' },
  ];

  return (
    <div className="min-h-screen bg-slate-50">
      <AppHeader onNewProject={() => setShowCreateModal(true)} />

      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-slate-900">Your projects</h1>
            <p className="mt-1 text-slate-500">Manage your captures and 3D reconstructions.</p>
          </div>
          <Button onClick={() => setShowCreateModal(true)}>
            <FiPlus className="h-4 w-4" />
            New project
          </Button>
        </div>

        {/* Stats */}
        {projects.length > 0 && (
          <div className="mt-6 grid grid-cols-2 gap-4 lg:grid-cols-4">
            {statCards.map((s) => (
              <Card key={s.label} className="p-5">
                <div className="flex items-center gap-3">
                  <span className={`grid h-10 w-10 place-items-center rounded-xl ${s.tone}`}>{s.icon}</span>
                  <div>
                    <p className="text-2xl font-bold text-slate-900">{s.value}</p>
                    <p className="text-xs font-medium text-slate-500">{s.label}</p>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )}

        {/* Grid */}
        <div className="mt-8">
          {isLoading && projects.length === 0 ? (
            <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {Array.from({ length: 6 }).map((_, i) => (
                <SkeletonCard key={i} />
              ))}
            </div>
          ) : projects.length === 0 ? (
            <Card className="flex flex-col items-center px-6 py-20 text-center">
              <span className="grid h-16 w-16 place-items-center rounded-2xl bg-brand-50 text-brand-600">
                <FiBox className="h-8 w-8" />
              </span>
              <h3 className="mt-5 text-lg font-semibold text-slate-900">No projects yet</h3>
              <p className="mt-1.5 max-w-sm text-slate-500">
                Create your first project, then upload photos or a video to generate a 3D model.
              </p>
              <Button onClick={() => setShowCreateModal(true)} className="mt-6">
                <FiPlus className="h-4 w-4" />
                Create project
              </Button>
            </Card>
          ) : (
            <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {projects.map((project) => (
                <Link key={project.id} to={`/project/${project.id}`} className="group">
                  <Card className="h-full transition-all duration-200 hover:-translate-y-0.5 hover:shadow-glow">
                    <div className="relative grid h-32 place-items-center overflow-hidden rounded-t-2xl bg-gradient-to-br from-slate-800 to-slate-900">
                      <div className="absolute inset-0 bg-grid-slate opacity-[0.08]" />
                      <FiBox className="h-10 w-10 text-brand-400/80 transition-transform group-hover:scale-110" />
                      <span className="absolute right-3 top-3">
                        <Badge tone={statusTone(project.status)} dot>{project.status}</Badge>
                      </span>
                    </div>
                    <div className="p-5">
                      <h3 className="font-semibold text-slate-900 line-clamp-2">{project.name}</h3>
                      <p className="mt-1 text-sm text-slate-500 line-clamp-2">
                        {project.description || 'No description'}
                      </p>
                      <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3 text-xs text-slate-400">
                        <span className="inline-flex items-center gap-1">
                          <FiImage className="h-3.5 w-3.5" />
                          {project.image_count || 0} images
                        </span>
                        <span>{new Date(project.created_at).toLocaleDateString()}</span>
                      </div>
                      <div className="mt-3 flex items-center justify-between">
                        <span className="inline-flex items-center gap-1 text-sm font-medium text-brand-600 opacity-0 transition-opacity group-hover:opacity-100">
                          Open <FiArrowRight className="h-3.5 w-3.5" />
                        </span>
                        <button
                          onClick={(e) => handleDeleteProject(project.id, project.name, e)}
                          className="rounded-lg px-2 py-1 text-xs font-medium text-slate-400 hover:bg-red-50 hover:text-red-600"
                        >
                          Delete
                        </button>
                      </div>
                    </div>
                  </Card>
                </Link>
              ))}
            </div>
          )}
        </div>
      </main>

      {/* Create modal */}
      <Modal
        open={showCreateModal}
        onClose={() => setShowCreateModal(false)}
        title="Create new project"
        description="Give your capture a name to get started."
        footer={
          <>
            <Button variant="outline" onClick={() => setShowCreateModal(false)}>Cancel</Button>
            <Button onClick={handleCreateProject} isLoading={creating} disabled={!newProject.name.trim()}>
              Create project
            </Button>
          </>
        }
      >
        <div className="space-y-4">
          <Input
            label="Project name"
            value={newProject.name}
            onChange={(e) => setNewProject((p) => ({ ...p, name: e.target.value }))}
            placeholder="e.g. Red sports car"
            autoFocus
          />
          <Textarea
            label="Description"
            value={newProject.description}
            onChange={(e) => setNewProject((p) => ({ ...p, description: e.target.value }))}
            placeholder="Optional — notes about this capture"
            rows={3}
          />
        </div>
      </Modal>
    </div>
  );
};

export default DashboardPage;
