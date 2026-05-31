import React from 'react';
import { Link } from 'react-router-dom';
import { cn } from '../../utils/cn';

interface LogoProps {
  to?: string;
  className?: string;
  /** Use light text for dark backgrounds. */
  light?: boolean;
}

export const Logo: React.FC<LogoProps> = ({ to = '/', className = '', light = false }) => (
  <Link to={to} className={cn('inline-flex items-center gap-2.5 group', className)}>
    <span className="grid h-9 w-9 place-items-center rounded-xl bg-brand-gradient shadow-glow transition-transform group-hover:scale-105">
      <svg viewBox="0 0 24 24" className="h-5 w-5 text-white" fill="none" aria-hidden="true">
        <path d="M5 15l7-9 7 9" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
        <path d="M5 15l7 4 7-4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    </span>
    <span className={cn('text-lg font-bold tracking-tight', light ? 'text-white' : 'text-slate-900')}>
      Reconstruct
    </span>
  </Link>
);

export default Logo;
