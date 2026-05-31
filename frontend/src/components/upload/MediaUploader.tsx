import React, { useCallback, useRef, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { FiUploadCloud, FiVideo, FiImage, FiX, FiFilm } from 'react-icons/fi';
import Button from '../ui/Button';
import { Spinner } from '../ui/Spinner';
import { extractFramesFromVideo } from '../../utils/videoFrames';
import { APP_CONFIG } from '../../config';
import { toast } from '../../stores/toast.store';
import { cn } from '../../utils/cn';

interface MediaUploaderProps {
  onUpload: (files: File[]) => Promise<void>;
  disabled?: boolean;
}

interface Item {
  id: string;
  file: File;
  url: string;
  source: 'photo' | 'frame';
}

const VIDEO_FORMATS = ['video/mp4', 'video/quicktime', 'video/webm', 'video/x-matroska'];
let idSeq = 0;

export const MediaUploader: React.FC<MediaUploaderProps> = ({ onUpload, disabled }) => {
  const [items, setItems] = useState<Item[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [extracting, setExtracting] = useState<{ progress: number; name: string } | null>(null);
  const [frameCount, setFrameCount] = useState(24);
  const frameCountRef = useRef(frameCount);
  frameCountRef.current = frameCount;

  const addFiles = useCallback((files: Item[]) => {
    setItems((prev) => [...prev, ...files]);
  }, []);

  const handleVideo = useCallback(
    async (file: File) => {
      setExtracting({ progress: 0, name: file.name });
      try {
        const frames = await extractFramesFromVideo(file, {
          frameCount: frameCountRef.current,
          onProgress: (progress) => setExtracting({ progress, name: file.name }),
        });
        addFiles(
          frames.map((f) => ({ id: `i${++idSeq}`, file: f.file, url: f.url, source: 'frame' as const }))
        );
        toast.success(`Extracted ${frames.length} frames`, `From ${file.name}`);
      } catch (err) {
        toast.error('Could not process video', err instanceof Error ? err.message : undefined);
      } finally {
        setExtracting(null);
      }
    },
    [addFiles]
  );

  const onDrop = useCallback(
    (accepted: File[]) => {
      const videos = accepted.filter((f) => f.type.startsWith('video/'));
      const images = accepted.filter(
        (f) => APP_CONFIG.allowedImageFormats.includes(f.type) && f.size <= APP_CONFIG.maxImageSize
      );

      if (images.length) {
        addFiles(
          images.map((f) => ({
            id: `i${++idSeq}`,
            file: f,
            url: URL.createObjectURL(f),
            source: 'photo' as const,
          }))
        );
      }
      // Process videos sequentially (one canvas pipeline at a time).
      videos.forEach((v) => void handleVideo(v));

      const rejected = accepted.length - images.length - videos.length;
      if (rejected > 0) toast.error(`${rejected} file(s) skipped`, 'Unsupported format or too large.');
    },
    [addFiles, handleVideo]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/png': ['.png'],
      'image/webp': ['.webp'],
      'video/*': ['.mp4', '.mov', '.webm', '.mkv'],
    },
    disabled: disabled || isUploading || !!extracting,
  });

  const removeItem = (id: string) => {
    setItems((prev) => {
      const target = prev.find((i) => i.id === id);
      if (target) URL.revokeObjectURL(target.url);
      return prev.filter((i) => i.id !== id);
    });
  };

  const clearAll = () => {
    items.forEach((i) => URL.revokeObjectURL(i.url));
    setItems([]);
  };

  const handleUpload = async () => {
    if (!items.length || isUploading) return;
    setIsUploading(true);
    try {
      await onUpload(items.map((i) => i.file));
      clearAll();
    } finally {
      setIsUploading(false);
    }
  };

  const frameCountItems = items.filter((i) => i.source === 'frame').length;
  const photoCount = items.filter((i) => i.source === 'photo').length;

  return (
    <div className="space-y-5">
      {/* Dropzone */}
      <div
        {...getRootProps()}
        className={cn(
          'relative grid place-items-center rounded-2xl border-2 border-dashed px-6 py-12 text-center transition-all',
          isDragActive
            ? 'border-brand-500 bg-brand-50'
            : 'border-slate-300 bg-slate-50/60 hover:border-brand-400 hover:bg-slate-50',
          (disabled || isUploading || extracting) && 'pointer-events-none opacity-60'
        )}
      >
        <input {...getInputProps()} />
        {extracting ? (
          <div className="flex flex-col items-center gap-3">
            <Spinner size={32} />
            <p className="font-medium text-slate-700">
              Extracting frames from video… {Math.round(extracting.progress * 100)}%
            </p>
            <div className="h-1.5 w-56 overflow-hidden rounded-full bg-slate-200">
              <div
                className="h-full rounded-full bg-brand-gradient transition-all"
                style={{ width: `${extracting.progress * 100}%` }}
              />
            </div>
            <p className="max-w-xs truncate text-xs text-slate-400">{extracting.name}</p>
          </div>
        ) : (
          <>
            <span className="mb-4 grid h-14 w-14 place-items-center rounded-2xl bg-white shadow-soft ring-1 ring-slate-100">
              <FiUploadCloud className="h-7 w-7 text-brand-600" />
            </span>
            <p className="text-base font-semibold text-slate-800">
              {isDragActive ? 'Drop your files here' : 'Drag & drop photos or a video'}
            </p>
            <p className="mt-1 text-sm text-slate-500">or click to browse from your device</p>
            <div className="mt-4 flex flex-wrap items-center justify-center gap-2 text-xs text-slate-400">
              <span className="inline-flex items-center gap-1 rounded-full bg-white px-2.5 py-1 ring-1 ring-slate-200">
                <FiImage className="h-3.5 w-3.5" /> JPEG · PNG · WebP
              </span>
              <span className="inline-flex items-center gap-1 rounded-full bg-white px-2.5 py-1 ring-1 ring-slate-200">
                <FiVideo className="h-3.5 w-3.5" /> MP4 · MOV · WebM
              </span>
            </div>
          </>
        )}
      </div>

      {/* Frames-per-video control */}
      <div className="flex flex-col gap-2 rounded-xl bg-slate-50 px-4 py-3 ring-1 ring-slate-100 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center gap-2 text-sm text-slate-600">
          <FiFilm className="h-4 w-4 text-brand-500" />
          <span>Frames to sample per video</span>
        </div>
        <div className="flex items-center gap-3">
          <input
            type="range"
            min={8}
            max={60}
            step={1}
            value={frameCount}
            disabled={!!extracting || isUploading}
            onChange={(e) => setFrameCount(Number(e.target.value))}
            className="h-1.5 w-40 cursor-pointer accent-brand-600"
          />
          <span className="w-8 text-right text-sm font-semibold text-slate-900">{frameCount}</span>
        </div>
      </div>

      {/* Selected media */}
      {items.length > 0 && (
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <p className="text-sm font-medium text-slate-700">
              {items.length} ready
              <span className="ml-2 text-slate-400">
                {photoCount > 0 && `${photoCount} photo${photoCount > 1 ? 's' : ''}`}
                {photoCount > 0 && frameCountItems > 0 && ' · '}
                {frameCountItems > 0 && `${frameCountItems} video frame${frameCountItems > 1 ? 's' : ''}`}
              </span>
            </p>
            {!isUploading && (
              <button onClick={clearAll} className="text-sm font-medium text-slate-400 hover:text-red-600">
                Clear all
              </button>
            )}
          </div>

          <div className="grid grid-cols-3 gap-2 sm:grid-cols-5 md:grid-cols-6">
            {items.map((item) => (
              <div key={item.id} className="group relative aspect-square overflow-hidden rounded-xl ring-1 ring-slate-200">
                <img src={item.url} alt="" className="h-full w-full object-cover" />
                {item.source === 'frame' && (
                  <span className="absolute bottom-1 left-1 rounded bg-black/60 px-1.5 py-0.5 text-[10px] font-medium text-white">
                    <FiFilm className="inline h-2.5 w-2.5" />
                  </span>
                )}
                {!isUploading && (
                  <button
                    type="button"
                    onClick={() => removeItem(item.id)}
                    className="absolute right-1 top-1 grid h-5 w-5 place-items-center rounded-full bg-slate-900/70 text-white opacity-0 transition-opacity group-hover:opacity-100"
                    aria-label="Remove"
                  >
                    <FiX className="h-3 w-3" />
                  </button>
                )}
              </div>
            ))}
          </div>

          <Button onClick={handleUpload} isLoading={isUploading} disabled={disabled} fullWidth size="lg">
            {!isUploading && <FiUploadCloud className="h-5 w-5" />}
            {isUploading ? `Uploading ${items.length}…` : `Upload ${items.length} image${items.length > 1 ? 's' : ''}`}
          </Button>
        </div>
      )}
    </div>
  );
};

export default MediaUploader;
