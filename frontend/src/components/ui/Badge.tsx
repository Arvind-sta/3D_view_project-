import React from 'react';
import { cn } from '../../utils/cn';

type Tone = 'gray' | 'green' | 'blue' | 'red' | 'amber' | 'brand';

const tones: Record<Tone, string> = {
  gray: 'bg-slate-100 text-slate-600 ring-slate-200',
  green: 'bg-emerald-50 text-emerald-700 ring-emerald-200',
  blue: 'bg-sky-50 text-sky-700 ring-sky-200',
  red: 'bg-red-50 text-red-700 ring-red-200',
  amber: 'bg-amber-50 text-amber-700 ring-amber-200',
  brand: 'bg-brand-50 text-brand-700 ring-brand-200',
};

interface BadgeProps {
  children: React.ReactNode;
  tone?: Tone;
  dot?: boolean;
  className?: string;
}

export const Badge: React.FC<BadgeProps> = ({ children, tone = 'gray', dot, className = '' }) => (
  <span
    className={cn(
      'inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium ring-1 ring-inset capitalize',
      tones[tone],
      className
    )}
  >
    {dot && <span className="h-1.5 w-1.5 rounded-full bg-current opacity-70" />}
    {children}
  </span>
);

/** Maps a backend status string to a badge tone. */
export function statusTone(status?: string): Tone {
  switch (status) {
    case 'completed':
    case 'done':
      return 'green';
    case 'processing':
      return 'blue';
    case 'pending':
      return 'amber';
    case 'failed':
      return 'red';
    default:
      return 'gray';
  }
}

export default Badge;
