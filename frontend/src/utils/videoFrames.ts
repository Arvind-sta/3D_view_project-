/**
 * In-browser video → frame extraction.
 *
 * Photogrammetry needs many overlapping still images. Rather than require the
 * backend to decode video, we sample evenly-spaced frames from the uploaded
 * clip on a <canvas> and hand them to the normal image-upload pipeline as JPEG
 * files. No server changes needed.
 */

export interface ExtractedFrame {
  file: File;
  url: string; // object URL for preview (caller revokes)
  time: number; // timestamp in the source video, seconds
}

export interface ExtractOptions {
  /** Target number of frames to sample across the clip. */
  frameCount?: number;
  /** JPEG quality 0–1. */
  quality?: number;
  /** Max width of an extracted frame (keeps file sizes reasonable). */
  maxWidth?: number;
  /** Called after each frame with progress 0–1. */
  onProgress?: (progress: number, framesDone: number) => void;
}

const DEFAULTS: Required<Omit<ExtractOptions, 'onProgress'>> = {
  frameCount: 24,
  quality: 0.85,
  maxWidth: 1280,
};

function loadVideo(file: File): Promise<HTMLVideoElement> {
  return new Promise((resolve, reject) => {
    const video = document.createElement('video');
    video.preload = 'auto';
    video.muted = true;
    video.playsInline = true;
    video.crossOrigin = 'anonymous';
    video.src = URL.createObjectURL(file);

    video.onloadedmetadata = () => {
      if (!video.duration || !isFinite(video.duration) || video.videoWidth === 0) {
        reject(new Error('Could not read this video. Try a different file.'));
        return;
      }
      resolve(video);
    };
    video.onerror = () => reject(new Error('This video format is not supported by your browser.'));
  });
}

function seek(video: HTMLVideoElement, time: number): Promise<void> {
  return new Promise((resolve, reject) => {
    const onSeeked = () => {
      video.removeEventListener('seeked', onSeeked);
      resolve();
    };
    video.addEventListener('seeked', onSeeked);
    const timeout = setTimeout(() => {
      video.removeEventListener('seeked', onSeeked);
      reject(new Error('Timed out while reading the video.'));
    }, 10000);
    video.addEventListener('seeked', () => clearTimeout(timeout), { once: true });
    video.currentTime = Math.min(time, video.duration - 0.05);
  });
}

function canvasToFile(canvas: HTMLCanvasElement, name: string, quality: number): Promise<File> {
  return new Promise((resolve, reject) => {
    canvas.toBlob(
      (blob) => {
        if (!blob) {
          reject(new Error('Failed to encode a frame.'));
          return;
        }
        resolve(new File([blob], name, { type: 'image/jpeg' }));
      },
      'image/jpeg',
      quality
    );
  });
}

/**
 * Sample evenly-spaced frames from a video file. The first and last ~5% of the
 * clip are skipped (often blurry / black).
 */
export async function extractFramesFromVideo(
  file: File,
  options: ExtractOptions = {}
): Promise<ExtractedFrame[]> {
  const opts = { ...DEFAULTS, ...options };
  const video = await loadVideo(file);

  try {
    const scale = video.videoWidth > opts.maxWidth ? opts.maxWidth / video.videoWidth : 1;
    const canvas = document.createElement('canvas');
    canvas.width = Math.round(video.videoWidth * scale);
    canvas.height = Math.round(video.videoHeight * scale);
    const ctx = canvas.getContext('2d');
    if (!ctx) throw new Error('Canvas is not supported in this browser.');

    const start = video.duration * 0.05;
    const end = video.duration * 0.95;
    const span = Math.max(end - start, 0.001);
    const count = Math.max(2, opts.frameCount);

    const frames: ExtractedFrame[] = [];
    for (let i = 0; i < count; i++) {
      const time = start + (span * i) / (count - 1);
      await seek(video, time);
      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
      const frameFile = await canvasToFile(
        canvas,
        `frame_${String(i + 1).padStart(3, '0')}.jpg`,
        opts.quality
      );
      frames.push({ file: frameFile, url: URL.createObjectURL(frameFile), time });
      options.onProgress?.((i + 1) / count, i + 1);
    }

    return frames;
  } finally {
    URL.revokeObjectURL(video.src);
    video.removeAttribute('src');
    video.load();
  }
}
