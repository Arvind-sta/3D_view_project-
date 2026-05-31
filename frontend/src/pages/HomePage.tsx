import React from 'react';
import { Link } from 'react-router-dom';
import {
  FiUploadCloud,
  FiCpu,
  FiBox,
  FiVideo,
  FiImage,
  FiDownload,
  FiZap,
  FiArrowRight,
} from 'react-icons/fi';
import { useAuthStore } from '../stores/auth.store';
import Button from '../components/ui/Button';
import Navbar from '../components/layout/Navbar';
import Footer from '../components/layout/Footer';

const steps = [
  {
    icon: <FiUploadCloud />,
    title: 'Upload media',
    desc: 'Drop in photos from multiple angles — or a short video. We sample frames automatically.',
  },
  {
    icon: <FiCpu />,
    title: 'We reconstruct',
    desc: 'Our photogrammetry pipeline aligns your images and builds a dense 3D point cloud and mesh.',
  },
  {
    icon: <FiBox />,
    title: 'Explore & export',
    desc: 'Orbit your model in the browser and download it as OBJ, GLTF, or PLY.',
  },
];

const features = [
  { icon: <FiVideo />, title: 'Video to 3D', desc: 'Upload a clip and we extract the best frames for you — no manual work.' },
  { icon: <FiImage />, title: 'Photo sets', desc: 'Bring your own multi-angle photos for maximum control and detail.' },
  { icon: <FiZap />, title: 'Fast pipeline', desc: 'Track every stage live with real-time progress as your model is built.' },
  { icon: <FiBox />, title: 'Interactive viewer', desc: 'Rotate, pan and zoom your reconstruction with a smooth WebGL viewer.' },
  { icon: <FiDownload />, title: 'Open formats', desc: 'Export to OBJ, GLTF and PLY for Blender, Unity, Unreal and more.' },
  { icon: <FiCpu />, title: 'Project workspace', desc: 'Organize every capture into projects and revisit them anytime.' },
];

const HomePage: React.FC = () => {
  const { isAuthenticated } = useAuthStore();

  return (
    <div className="min-h-screen bg-white">
      <Navbar />

      {/* Hero */}
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 -z-10 bg-grid-slate opacity-60 [mask-image:radial-gradient(ellipse_at_top,black,transparent_70%)]" />
        <div className="absolute left-1/2 top-[-10rem] -z-10 h-[28rem] w-[28rem] -translate-x-1/2 rounded-full bg-brand-200/40 blur-3xl" />

        <div className="mx-auto max-w-7xl px-4 pb-20 pt-20 text-center sm:px-6 lg:px-8 lg:pt-28">
          <div className="mx-auto inline-flex items-center gap-2 rounded-full border border-slate-200 bg-white px-3.5 py-1.5 text-xs font-medium text-slate-600 shadow-soft animate-fade-in">
            <span className="grid h-4 w-4 place-items-center rounded-full bg-brand-gradient text-white">
              <FiZap className="h-2.5 w-2.5" />
            </span>
            Photogrammetry, right in your browser
          </div>

          <h1 className="mx-auto mt-6 max-w-3xl text-4xl font-extrabold tracking-tight text-slate-900 sm:text-5xl lg:text-6xl animate-fade-up">
            Turn <span className="text-gradient">photos &amp; video</span> into
            <br className="hidden sm:block" /> interactive 3D models
          </h1>
          <p className="mx-auto mt-6 max-w-2xl text-lg text-slate-600 animate-fade-up" style={{ animationDelay: '60ms' }}>
            Capture any object from a few angles and let Reconstruct generate a clean, downloadable
            3D model in minutes — no scanner, no special hardware.
          </p>

          <div className="mt-9 flex flex-col items-center justify-center gap-3 sm:flex-row animate-fade-up" style={{ animationDelay: '120ms' }}>
            <Link to={isAuthenticated ? '/dashboard' : '/register'}>
              <Button size="lg">
                Start creating
                <FiArrowRight className="h-5 w-5" />
              </Button>
            </Link>
            <Link to="/gallery">
              <Button size="lg" variant="outline">View gallery</Button>
            </Link>
          </div>

          {/* Hero preview */}
          <div className="mx-auto mt-16 max-w-4xl animate-scale-in">
            <div className="rounded-2xl border border-slate-200 bg-white p-2 shadow-card">
              <div className="relative grid aspect-[16/9] place-items-center overflow-hidden rounded-xl bg-gradient-to-br from-slate-900 to-slate-800">
                <div className="absolute inset-0 bg-grid-slate opacity-[0.07]" />
                <div className="relative flex flex-col items-center text-slate-300">
                  <FiBox className="h-20 w-20 animate-float text-brand-400" />
                  <p className="mt-4 text-sm">Your 3D model, ready to orbit</p>
                </div>
                <div className="absolute bottom-4 left-4 flex gap-2">
                  <span className="rounded-full bg-white/10 px-3 py-1 text-xs text-white backdrop-blur">OBJ</span>
                  <span className="rounded-full bg-white/10 px-3 py-1 text-xs text-white backdrop-blur">GLTF</span>
                  <span className="rounded-full bg-white/10 px-3 py-1 text-xs text-white backdrop-blur">PLY</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* How it works */}
      <section id="how" className="mx-auto max-w-7xl px-4 py-20 sm:px-6 lg:px-8">
        <div className="text-center">
          <p className="text-sm font-semibold uppercase tracking-wider text-brand-600">How it works</p>
          <h2 className="mt-2 text-3xl font-bold tracking-tight text-slate-900">From capture to model in three steps</h2>
        </div>
        <div className="mt-12 grid gap-6 md:grid-cols-3">
          {steps.map((s, i) => (
            <div key={s.title} className="relative rounded-2xl border border-slate-200 bg-white p-7 shadow-card">
              <span className="absolute right-6 top-6 text-5xl font-black text-slate-100">{i + 1}</span>
              <span className="grid h-12 w-12 place-items-center rounded-xl bg-brand-50 text-xl text-brand-600">
                {s.icon}
              </span>
              <h3 className="mt-5 text-lg font-semibold text-slate-900">{s.title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-slate-500">{s.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Features */}
      <section id="features" className="bg-slate-50 py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <p className="text-sm font-semibold uppercase tracking-wider text-brand-600">Features</p>
            <h2 className="mt-2 text-3xl font-bold tracking-tight text-slate-900">Everything you need to go 3D</h2>
          </div>
          <div className="mt-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {features.map((f) => (
              <div key={f.title} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-soft transition-shadow hover:shadow-card">
                <span className="grid h-11 w-11 place-items-center rounded-xl bg-brand-gradient text-white shadow-glow">
                  {f.icon}
                </span>
                <h3 className="mt-4 font-semibold text-slate-900">{f.title}</h3>
                <p className="mt-1.5 text-sm leading-relaxed text-slate-500">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="mx-auto max-w-7xl px-4 py-20 sm:px-6 lg:px-8">
        <div className="relative overflow-hidden rounded-3xl bg-slate-900 px-8 py-16 text-center shadow-card">
          <div className="absolute inset-0 bg-grid-slate opacity-[0.06]" />
          <div className="absolute -right-20 -top-20 h-72 w-72 rounded-full bg-brand-500/30 blur-3xl" />
          <div className="relative">
            <h2 className="text-3xl font-bold tracking-tight text-white sm:text-4xl">
              Ready to build your first 3D model?
            </h2>
            <p className="mx-auto mt-4 max-w-xl text-slate-300">
              Create a free account and turn your photos or video into a model in minutes.
            </p>
            <div className="mt-8 flex justify-center">
              <Link to={isAuthenticated ? '/dashboard' : '/register'}>
                <Button size="lg">
                  {isAuthenticated ? 'Go to dashboard' : 'Get started free'}
                  <FiArrowRight className="h-5 w-5" />
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </section>

      <Footer />
    </div>
  );
};

export default HomePage;
