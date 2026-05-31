import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FiBox, FiEye, FiClock, FiArrowRight } from 'react-icons/fi';
import { reconstructionService } from '../services/reconstruction.service';
import { useAuthStore } from '../stores/auth.store';
import Button from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { Badge, statusTone } from '../components/ui/Badge';
import { SkeletonCard } from '../components/ui/Skeleton';
import Navbar from '../components/layout/Navbar';
import Footer from '../components/layout/Footer';
import AppHeader from '../components/layout/AppHeader';
import type { ReconstructionModel } from '../types/api';

const GalleryPage: React.FC = () => {
  const { isAuthenticated } = useAuthStore();
  const [models, setModels] = useState<ReconstructionModel[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadModels();
  }, []);

  const loadModels = async () => {
    setIsLoading(true);
    try {
      const data = await reconstructionService.listModels();
      setModels(data);
    } catch (error) {
      console.error('Failed to load models:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen flex-col bg-slate-50">
      {isAuthenticated ? <AppHeader /> : <Navbar />}

      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-10 sm:px-6 lg:px-8">
        <div className="max-w-2xl">
          <h1 className="text-3xl font-bold tracking-tight text-slate-900">Gallery</h1>
          <p className="mt-2 text-slate-500">
            Explore 3D models reconstructed from photos and video.
          </p>
        </div>

        <div className="mt-8">
          {isLoading ? (
            <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {Array.from({ length: 6 }).map((_, i) => (
                <SkeletonCard key={i} />
              ))}
            </div>
          ) : models.length === 0 ? (
            <Card className="flex flex-col items-center px-6 py-20 text-center">
              <span className="grid h-16 w-16 place-items-center rounded-2xl bg-brand-50 text-brand-600">
                <FiBox className="h-8 w-8" />
              </span>
              <h3 className="mt-5 text-lg font-semibold text-slate-900">No models yet</h3>
              <p className="mt-1.5 max-w-sm text-slate-500">
                {isAuthenticated
                  ? 'Create a project and upload photos or a video to generate your first 3D model.'
                  : 'Sign in to create your own 3D models from photos and video.'}
              </p>
              <Link to={isAuthenticated ? '/dashboard' : '/register'}>
                <Button className="mt-6">
                  {isAuthenticated ? 'Go to dashboard' : 'Get started'}
                  <FiArrowRight className="h-4 w-4" />
                </Button>
              </Link>
            </Card>
          ) : (
            <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {models.map((model) => {
                const done = model.status === 'done' || (model.status as string) === 'completed';
                const inner = (
                  <Card className="group h-full overflow-hidden transition-all duration-200 hover:-translate-y-0.5 hover:shadow-glow">
                    <div className="relative aspect-video overflow-hidden bg-gradient-to-br from-slate-800 to-slate-900">
                      <div className="absolute inset-0 bg-grid-slate opacity-[0.08]" />
                      {model.thumbnail ? (
                        <img src={model.thumbnail} alt={model.name} className="h-full w-full object-cover" />
                      ) : (
                        <div className="grid h-full w-full place-items-center">
                          <FiBox className="h-14 w-14 text-brand-400/80 transition-transform group-hover:scale-110" />
                        </div>
                      )}
                      <span className="absolute right-3 top-3">
                        <Badge tone={statusTone(model.status)} dot>{model.status}</Badge>
                      </span>
                      {done && (
                        <div className="absolute inset-0 grid place-items-center bg-slate-900/0 transition-colors group-hover:bg-slate-900/40">
                          <span className="flex items-center gap-2 rounded-full bg-white/95 px-4 py-2 text-sm font-semibold text-slate-900 opacity-0 transition-opacity group-hover:opacity-100">
                            <FiEye className="h-4 w-4" /> View model
                          </span>
                        </div>
                      )}
                    </div>
                    <div className="p-5">
                      <h3 className="truncate font-semibold text-slate-900">{model.name}</h3>
                      <div className="mt-3 flex items-center justify-between text-xs text-slate-400">
                        <span className="inline-flex items-center gap-1">
                          <FiClock className="h-3.5 w-3.5" />
                          {new Date(model.created_at).toLocaleDateString()}
                        </span>
                        {model.vertex_count != null && (
                          <span>{model.vertex_count.toLocaleString()} verts</span>
                        )}
                      </div>
                    </div>
                  </Card>
                );

                return done ? (
                  <Link key={model.id} to={`/model/${model.id}/viewer`}>
                    {inner}
                  </Link>
                ) : (
                  <div key={model.id}>{inner}</div>
                );
              })}
            </div>
          )}
        </div>
      </main>

      {!isAuthenticated && <Footer />}
    </div>
  );
};

export default GalleryPage;
