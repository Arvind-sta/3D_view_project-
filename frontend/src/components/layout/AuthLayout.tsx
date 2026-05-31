import React from 'react';
import { FiCheck } from 'react-icons/fi';
import Logo from './Logo';

interface AuthLayoutProps {
  title: string;
  subtitle: string;
  children: React.ReactNode;
}

const perks = [
  'Turn photos or video into 3D in minutes',
  'Interactive in-browser model viewer',
  'Export to OBJ, GLTF and PLY',
];

/** Two-pane authentication layout: branded showcase + form. */
export const AuthLayout: React.FC<AuthLayoutProps> = ({ title, subtitle, children }) => (
  <div className="flex min-h-screen">
    {/* Brand panel */}
    <div className="relative hidden w-1/2 overflow-hidden bg-slate-900 lg:block">
      <div className="absolute inset-0 bg-grid-slate opacity-[0.06]" />
      <div className="absolute -left-20 top-24 h-80 w-80 rounded-full bg-brand-500/30 blur-3xl" />
      <div className="absolute bottom-0 right-0 h-72 w-72 rounded-full bg-fuchsia-500/20 blur-3xl" />
      <div className="relative flex h-full flex-col justify-between p-12">
        <Logo light />
        <div>
          <h2 className="max-w-md text-4xl font-bold leading-tight text-white">
            Build 3D models from the world around you.
          </h2>
          <ul className="mt-8 space-y-3">
            {perks.map((p) => (
              <li key={p} className="flex items-center gap-3 text-slate-300">
                <span className="grid h-6 w-6 place-items-center rounded-full bg-brand-gradient text-white">
                  <FiCheck className="h-3.5 w-3.5" />
                </span>
                {p}
              </li>
            ))}
          </ul>
        </div>
        <p className="text-sm text-slate-500">© {new Date().getFullYear()} Reconstruct</p>
      </div>
    </div>

    {/* Form panel */}
    <div className="flex w-full items-center justify-center bg-slate-50 px-4 py-12 lg:w-1/2">
      <div className="w-full max-w-md animate-fade-up">
        <div className="mb-8 lg:hidden">
          <Logo />
        </div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">{title}</h1>
        <p className="mt-1.5 text-slate-500">{subtitle}</p>
        <div className="mt-8">{children}</div>
      </div>
    </div>
  </div>
);

export default AuthLayout;
