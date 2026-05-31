import React from 'react';
import { cn } from '../../utils/cn';

interface DivProps {
  children: React.ReactNode;
  className?: string;
}

export const Card: React.FC<DivProps & React.HTMLAttributes<HTMLDivElement>> = ({
  children,
  className = '',
  ...props
}) => {
  return (
    <div
      className={cn(
        'bg-white rounded-2xl border border-slate-200/80 shadow-card',
        className
      )}
      {...props}
    >
      {children}
    </div>
  );
};

export const CardHeader: React.FC<DivProps> = ({ children, className = '' }) => (
  <div className={cn('px-6 pt-6 pb-4', className)}>{children}</div>
);

export const CardTitle: React.FC<DivProps> = ({ children, className = '' }) => (
  <h3 className={cn('text-lg font-semibold text-slate-900 tracking-tight', className)}>
    {children}
  </h3>
);

export const CardDescription: React.FC<DivProps> = ({ children, className = '' }) => (
  <p className={cn('text-sm text-slate-500 mt-1', className)}>{children}</p>
);

export const CardContent: React.FC<DivProps> = ({ children, className = '' }) => (
  <div className={cn('px-6 pb-6', className)}>{children}</div>
);

export const CardFooter: React.FC<DivProps> = ({ children, className = '' }) => (
  <div className={cn('px-6 py-4 border-t border-slate-100 bg-slate-50/60 rounded-b-2xl', className)}>
    {children}
  </div>
);

export default Card;
