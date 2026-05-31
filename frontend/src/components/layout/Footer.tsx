import React from 'react';
import { Link } from 'react-router-dom';
import { FiGithub } from 'react-icons/fi';
import Logo from './Logo';

export const Footer: React.FC = () => (
  <footer className="border-t border-slate-200 bg-white">
    <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
      <div className="flex flex-col items-start justify-between gap-8 md:flex-row md:items-center">
        <div className="max-w-sm">
          <Logo />
          <p className="mt-3 text-sm text-slate-500">
            Turn ordinary photos and video into interactive 3D models, right in your browser.
          </p>
        </div>
        <div className="grid grid-cols-2 gap-x-12 gap-y-2 text-sm">
          <Link to="/gallery" className="text-slate-500 hover:text-slate-900">Gallery</Link>
          <a href="#features" className="text-slate-500 hover:text-slate-900">Features</a>
          <Link to="/register" className="text-slate-500 hover:text-slate-900">Get started</Link>
          <a href="#how" className="text-slate-500 hover:text-slate-900">How it works</a>
        </div>
      </div>
      <div className="mt-10 flex flex-col items-center justify-between gap-4 border-t border-slate-100 pt-6 sm:flex-row">
        <p className="text-sm text-slate-400">© {new Date().getFullYear()} Reconstruct. Built with Django & React.</p>
        <a href="#" className="text-slate-400 hover:text-slate-700" aria-label="GitHub">
          <FiGithub className="h-5 w-5" />
        </a>
      </div>
    </div>
  </footer>
);

export default Footer;
