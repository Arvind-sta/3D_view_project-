import React from 'react';
import { cn } from '../../utils/cn';

export const Skeleton: React.FC<{ className?: string }> = ({ className = '' }) => (
  <div className={cn('skeleton', className)} />
);

/** Placeholder card matching the project/model grid card footprint. */
export const SkeletonCard: React.FC = () => (
  <div className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-card">
    <Skeleton className="h-32 w-full rounded-xl" />
    <Skeleton className="mt-4 h-4 w-2/3" />
    <Skeleton className="mt-2 h-3 w-1/2" />
    <div className="mt-4 flex justify-between">
      <Skeleton className="h-3 w-16" />
      <Skeleton className="h-3 w-20" />
    </div>
  </div>
);

export default Skeleton;
