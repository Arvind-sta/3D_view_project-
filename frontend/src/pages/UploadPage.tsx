import React, { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { FiArrowLeft, FiZap, FiCheckCircle, FiInfo } from 'react-icons/fi';
import { useProjectStore } from '../stores/project.store';
import { reconstructionService } from '../services/reconstruction.service';
import Button from '../components/ui/Button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { PageLoader } from '../components/ui/Spinner';
import { Badge } from '../components/ui/Badge';
import AppHeader from '../components/layout/AppHeader';
import MediaUploader from '../components/upload/MediaUploader';
import { toast } from '../stores/toast.store';
import { cn } from '../utils/cn';

const MIN_IMAGES = 4;
const RECOMMENDED = 20;

const tips = [
  'Capture the object from many angles — walk all the way around it.',
  'Keep good, even lighting and avoid harsh shadows or reflections.',
  'Overlap each shot by ~60% so neighbouring photos share detail.',
  'A slow 20–30s video orbit works great — we sample frames for you.',
];

const UploadPage: React.FC = () => {
  const { projectId } = useParams<{ projectId: string }>();
  const navigate = useNavigate();
  const { currentProject, currentImages, fetchProject, uploadImages } = useProjectStore();
  const [isReconstructing, setIsReconstructing] = useState(false);

  useEffect(() => {
    if (projectId) fetchProject(projectId);
  }, [projectId, fetchProject]);

  const handleUpload = async (files: File[]) => {
    if (!projectId) return;
    await uploadImages(projectId, files);
    toast.success(`Uploaded ${files.length} image${files.length > 1 ? 's' : ''}`);
  };

  const handleStartReconstruction = async () => {
    if (!projectId) return;
    setIsReconstructing(true);
    try {
      await reconstructionService.start(projectId);
      toast.success('Reconstruction started', 'Tracking progress in the viewer.');
      navigate(`/project/${projectId}/viewer`);
    } catch (error) {
      toast.error('Could not start reconstruction', error instanceof Error ? error.message : undefined);
    } finally {
      setIsReconstructing(false);
    }
  };

  if (!currentProject) {
    return (
      <div className="min-h-screen bg-slate-50">
        <AppHeader />
        <PageLoader label="Loading project…" />
      </div>
    );
  }

  const count = currentImages.length;
  const canReconstruct = count >= MIN_IMAGES;
  const progressPct = Math.min(100, Math.round((count / RECOMMENDED) * 100));

  return (
    <div className="min-h-screen bg-slate-50">
      <AppHeader />

      <main className="mx-auto max-w-5xl px-4 py-8 sm:px-6 lg:px-8">
        {/* Page heading */}
        <Link to="/dashboard" className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-500 hover:text-slate-900">
          <FiArrowLeft className="h-4 w-4" />
          Back to projects
        </Link>
        <div className="mt-3 flex flex-wrap items-center gap-3">
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">{currentProject.name}</h1>
          <Badge tone="brand">Upload &amp; reconstruct</Badge>
        </div>
        {currentProject.description && (
          <p className="mt-1 text-slate-500">{currentProject.description}</p>
        )}

        <div className="mt-8 grid gap-6 lg:grid-cols-3">
          {/* Uploader */}
          <div className="lg:col-span-2">
            <Card>
              <CardHeader>
                <CardTitle>Add your media</CardTitle>
                <CardDescription>
                  Upload photos from multiple angles, or drop in a video — we’ll extract frames automatically.
                </CardDescription>
              </CardHeader>
              <CardContent>
                <MediaUploader onUpload={handleUpload} disabled={isReconstructing} />
              </CardContent>
            </Card>

            {/* Uploaded images preview */}
            {count > 0 && (
              <Card className="mt-6">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-base">
                    Uploaded images
                    <Badge tone="gray">{count}</Badge>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-4 gap-2 sm:grid-cols-6">
                    {currentImages.map((image) => (
                      <img
                        key={image.id}
                        src={(image as any).thumbnail || (image as any).file}
                        alt="Uploaded"
                        className="aspect-square w-full rounded-lg object-cover ring-1 ring-slate-200"
                      />
                    ))}
                  </div>
                </CardContent>
              </Card>
            )}
          </div>

          {/* Sidebar: status + reconstruct + tips */}
          <div className="space-y-6">
            <Card className="sticky top-20">
              <CardContent className="pt-6">
                <div className="flex items-end justify-between">
                  <div>
                    <p className="text-3xl font-bold text-slate-900">{count}</p>
                    <p className="text-sm text-slate-500">images uploaded</p>
                  </div>
                  {canReconstruct ? (
                    <Badge tone="green" dot>Ready</Badge>
                  ) : (
                    <Badge tone="amber" dot>Need {MIN_IMAGES - count} more</Badge>
                  )}
                </div>

                {/* progress to recommended */}
                <div className="mt-4">
                  <div className="h-2 overflow-hidden rounded-full bg-slate-100">
                    <div
                      className={cn(
                        'h-full rounded-full transition-all duration-500',
                        canReconstruct ? 'bg-brand-gradient' : 'bg-amber-400'
                      )}
                      style={{ width: `${Math.max(progressPct, 4)}%` }}
                    />
                  </div>
                  <p className="mt-2 text-xs text-slate-400">
                    {count < RECOMMENDED
                      ? `${RECOMMENDED}+ images recommended for best quality`
                      : 'Great — you have plenty of coverage!'}
                  </p>
                </div>

                <Button
                  fullWidth
                  size="lg"
                  className="mt-5"
                  onClick={handleStartReconstruction}
                  disabled={!canReconstruct}
                  isLoading={isReconstructing}
                >
                  {!isReconstructing && <FiZap className="h-5 w-5" />}
                  {isReconstructing ? 'Starting…' : 'Create 3D model'}
                </Button>
                {!canReconstruct && (
                  <p className="mt-2 text-center text-xs text-slate-400">
                    Add at least {MIN_IMAGES} images to begin.
                  </p>
                )}
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-base">
                  <FiInfo className="text-brand-500" /> Capture tips
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ul className="space-y-2.5">
                  {tips.map((t) => (
                    <li key={t} className="flex gap-2 text-sm text-slate-600">
                      <FiCheckCircle className="mt-0.5 h-4 w-4 flex-shrink-0 text-emerald-500" />
                      <span>{t}</span>
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>
    </div>
  );
};

export default UploadPage;
