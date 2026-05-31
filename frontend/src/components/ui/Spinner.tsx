import React from 'react';
import { cn } from '../../utils/cn';

interface SpinnerProps {
  className?: string;
  size?: number;
}

export const Spinner: React.FC<SpinnerProps> = ({ className = '', size = 20 }) => (
  <svg
    className={cn('animate-spin text-brand-600', className)}
    style={{ width: size, height: size }}
    fill="none"
    viewBox="0 0 24 24"
    aria-label="Loading"
    role="status"
  >
    <circle className="opacity-20" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
    <path className="opacity-90" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
  </svg>
);

/** Full-area centered loading state. */
export const PageLoader: React.FC<{ label?: string; className?: string }> = ({
  label = 'Loading…',
  className = '',
}) => (
  <div className={cn('flex flex-col items-center justify-center gap-3 py-20', className)}>
    <Spinner size={32} />
    <p className="text-sm text-slate-500">{label}</p>
  </div>
);

export default Spinner;
