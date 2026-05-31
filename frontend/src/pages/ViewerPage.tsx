import React, { useEffect, useRef, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { FiArrowLeft, FiDownload, FiRefreshCw, FiAlertTriangle, FiChevronDown } from 'react-icons/fi';
import { useProjectStore } from '../stores/project.store';
import { reconstructionService } from '../services/reconstruction.service';
import Button from '../components/ui/Button';
import { Badge, statusTone } from '../components/ui/Badge';
import Logo from '../components/layout/Logo';
import CarViewer from '../components/viewer/CarViewer';
import { toast } from '../stores/toast.store';
import { cn } from '../utils/cn';
import type { ReconstructionModel, ReconstructionStatus } from '../types/api';

const FORMATS: Array<'gltf' | 'obj' | 'ply'> = ['gltf', 'obj', 'ply'];

const ViewerPage: React.FC = () => {
  const { projectId } = useParams<{ projectId: string; modelId?: string }>();
  const { currentProject, fetchProject } = useProjectStore();
  const [model, setModel] = useState<ReconstructionModel | null>(null);
  const [status, setStatus] = useState<ReconstructionStatus | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [downloadOpen, setDownloadOpen] = useState(false);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const menuRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (projectId) {
      fetchProject(projectId);
      loadModelStatus();
    }
    return () => {
      if (pollRef.current) clearInterval(pollRef.current);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [projectId, fetchProject]);

  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) setDownloadOpen(false);
    };
    document.addEventListener('mousedown', onClick);
    return () => document.removeEventListener('mousedown', onClick);
  }, []);

  const loadModelStatus = async () => {
    if (!projectId) return;
    setIsLoading(true);
    try {
      const existing = await reconstructionService.listModels();
      const projectModel = existing.find((m) => m.project === projectId);
      if (projectModel) {
        setModel(projectModel);
        if (projectModel.status === 'processing' || projectModel.status === 'pending') {
          pollStatus(projectModel.id);
        }
      }
    } catch (error) {
      console.error('Failed to load model:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const pollStatus = (id: string) => {
    if (pollRef.current) clearInterval(pollRef.current);
    pollRef.current = setInterval(async () => {
      try {
        const statusData = await reconstructionService.getStatus(id);
        setStatus(statusData);
        if (statusData.status === 'done' || statusData.status === 'failed') {
          if (pollRef.current) clearInterval(pollRef.current);
          if (statusData.status === 'done') toast.success('Reconstruction complete!');
          if (statusData.status === 'failed') toast.error('Reconstruction failed');
          loadModelStatus();
        }
      } catch {
        if (pollRef.current) clearInterval(pollRef.current);
      }
    }, 3000);
  };

  const handleDownload = async (format: 'obj' | 'gltf' | 'ply') => {
    if (!model) return;
    setDownloadOpen(false);
    try {
      const blob = await reconstructionService.downloadModel(model.id, format);
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${currentProject?.name || 'model'}.${format}`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      toast.success(`Downloading ${format.toUpperCase()}`);
    } catch (error) {
      toast.error('Download failed', error instanceof Error ? error.message : undefined);
    }
  };

  const isDone = model?.status === 'done' || (model?.status as string) === 'completed';
  const isProcessing = status?.status === 'processing' || model?.status === 'processing' || model?.status === 'pending';
  const isFailed = model?.status === 'failed' || status?.status === 'failed';
  const progress = status?.progress ?? model?.progress ?? 0;

  return (
    <div className="flex h-screen flex-col bg-slate-900">
      {/* Top bar */}
      <header className="flex-shrink-0 border-b border-slate-800 bg-slate-900/90 backdrop-blur">
        <div className="flex items-center justify-between px-4 py-3">
          <div className="flex items-center gap-4">
            <Link to="/dashboard" className="grid h-9 w-9 place-items-center rounded-lg text-slate-400 hover:bg-slate-800 hover:text-white">
              <FiArrowLeft className="h-5 w-5" />
            </Link>
            <div className="hidden sm:block">
              <Logo light />
            </div>
            <div className="border-l border-slate-800 pl-4">
              <h1 className="text-sm font-semibold text-white">
                {currentProject?.name || '3D model viewer'}
              </h1>
              {model && (
                <div className="mt-0.5">
                  <Badge tone={statusTone(model.status)} dot>{model.status}</Badge>
                </div>
              )}
            </div>
          </div>

          {isDone && (
            <div className="relative" ref={menuRef}>
              <Button size="sm" onClick={() => setDownloadOpen((v) => !v)}>
                <FiDownload className="h-4 w-4" />
                Download
                <FiChevronDown className="h-4 w-4" />
              </Button>
              {downloadOpen && (
                <div className="absolute right-0 mt-2 w-40 overflow-hidden rounded-xl border border-slate-200 bg-white shadow-card animate-scale-in">
                  {FORMATS.map((f) => (
                    <button
                      key={f}
                      onClick={() => handleDownload(f)}
                      className="flex w-full items-center justify-between px-4 py-2.5 text-sm text-slate-700 hover:bg-slate-50"
                    >
                      <span className="uppercase">{f}</span>
                      <FiDownload className="h-3.5 w-3.5 text-slate-400" />
                    </button>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Processing banner */}
        {isProcessing && (
          <div className="flex items-center gap-3 border-t border-slate-800 bg-slate-800/60 px-4 py-2.5">
            <FiRefreshCw className="h-4 w-4 animate-spin text-brand-400" />
            <span className="text-sm text-slate-200">
              {status?.stage || 'Processing your model…'}
            </span>
            <div className="ml-2 hidden h-1.5 flex-1 overflow-hidden rounded-full bg-slate-700 sm:block">
              <div
                className="h-full rounded-full bg-brand-gradient transition-all duration-500"
                style={{ width: `${progress}%` }}
              />
            </div>
            <span className="text-sm font-medium text-brand-300">{progress}%</span>
          </div>
        )}

        {isFailed && (
          <div className="flex items-center gap-2 border-t border-red-900/50 bg-red-950/40 px-4 py-2.5 text-sm text-red-300">
            <FiAlertTriangle className="h-4 w-4" />
            {model?.error_message || status?.error_message || 'Reconstruction failed. Try uploading more images.'}
          </div>
        )}
      </header>

      {/* Viewer */}
      <div className="relative flex-1">
        {isLoading ? (
          <div className="flex h-full flex-col items-center justify-center gap-3 text-slate-400">
            <div className="h-10 w-10 animate-spin rounded-full border-2 border-slate-700 border-t-brand-400" />
            <p className="text-sm">Loading model…</p>
          </div>
        ) : (
          <CarViewer modelUrl={(model as any)?.model_url} autoRotate={isDone} />
        )}

        {/* Empty / not-started hint overlay */}
        {!isLoading && !model && (
          <div className="pointer-events-none absolute inset-x-0 bottom-8 flex justify-center">
            <div className={cn('pointer-events-auto rounded-full bg-slate-800/80 px-4 py-2 text-sm text-slate-300 backdrop-blur')}>
              No model yet — go back and start a reconstruction.
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ViewerPage;
