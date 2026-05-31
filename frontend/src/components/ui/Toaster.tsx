import React from 'react';
import { FiCheckCircle, FiAlertCircle, FiInfo, FiX } from 'react-icons/fi';
import { useToastStore, type ToastType } from '../../stores/toast.store';
import { cn } from '../../utils/cn';

const config: Record<ToastType, { icon: React.ReactNode; ring: string; iconColor: string }> = {
  success: { icon: <FiCheckCircle />, ring: 'ring-emerald-200', iconColor: 'text-emerald-500' },
  error: { icon: <FiAlertCircle />, ring: 'ring-red-200', iconColor: 'text-red-500' },
  info: { icon: <FiInfo />, ring: 'ring-brand-200', iconColor: 'text-brand-500' },
};

export const Toaster: React.FC = () => {
  const { toasts, dismiss } = useToastStore();

  return (
    <div className="fixed bottom-5 right-5 z-[100] flex w-full max-w-sm flex-col gap-3">
      {toasts.map((t) => {
        const c = config[t.type];
        return (
          <div
            key={t.id}
            className={cn(
              'flex items-start gap-3 rounded-xl bg-white p-4 shadow-card ring-1 animate-slide-in-right',
              c.ring
            )}
          >
            <span className={cn('mt-0.5 text-lg', c.iconColor)}>{c.icon}</span>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-semibold text-slate-900">{t.title}</p>
              {t.description && <p className="mt-0.5 text-sm text-slate-500">{t.description}</p>}
            </div>
            <button
              onClick={() => dismiss(t.id)}
              className="text-slate-400 hover:text-slate-700"
              aria-label="Dismiss"
            >
              <FiX />
            </button>
          </div>
        );
      })}
    </div>
  );
};

export default Toaster;
