import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Sparkles, Menu, X } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function Navbar() {
  const { isAuthenticated } = useAuth();
  const [open, setOpen] = useState(false);

  return (
    <header className="sticky top-0 z-40 border-b border-slate-200/80 bg-white/90 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3.5 sm:px-6 lg:px-8">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-navy-800 to-brand-purple text-white shadow-sm">
            <Sparkles className="h-5 w-5" />
          </div>
          <span className="text-xl font-extrabold tracking-tight text-navy-900">
            Resume<span className="text-brand-purple">IQ</span>
          </span>
        </Link>

        <nav className="hidden items-center gap-7 text-sm font-medium text-slate-600 md:flex">
          <a href="#home" className="transition hover:text-navy-900">
            Home
          </a>
          <a href="#features" className="transition hover:text-navy-900">
            Features
          </a>
          <a href="#how-it-works" className="transition hover:text-navy-900">
            How It Works
          </a>
          <a href="#about" className="transition hover:text-navy-900">
            About
          </a>
          {isAuthenticated ? (
            <Link to="/dashboard" className="btn-primary py-2">
              Dashboard
            </Link>
          ) : (
            <>
              <Link to="/login" className="font-semibold text-navy-900 transition hover:text-brand-purple">
                Login
              </Link>
              <Link to="/register" className="btn-primary py-2">
                Get Started
              </Link>
            </>
          )}
        </nav>

        <button
          type="button"
          onClick={() => setOpen(!open)}
          className="rounded-xl border border-slate-200 p-2 text-navy-900 md:hidden"
          aria-label="Toggle menu"
        >
          {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>

      {open && (
        <div className="border-t border-slate-200 bg-white px-4 py-4 md:hidden">
          <div className="flex flex-col space-y-3 text-sm font-medium text-slate-700">
            <a href="#home" onClick={() => setOpen(false)}>
              Home
            </a>
            <a href="#features" onClick={() => setOpen(false)}>
              Features
            </a>
            <a href="#how-it-works" onClick={() => setOpen(false)}>
              How It Works
            </a>
            <a href="#about" onClick={() => setOpen(false)}>
              About
            </a>
            {isAuthenticated ? (
              <Link to="/dashboard" className="btn-primary w-full justify-center" onClick={() => setOpen(false)}>
                Dashboard
              </Link>
            ) : (
              <div className="flex flex-col gap-2 pt-2">
                <Link to="/login" className="btn-secondary w-full justify-center" onClick={() => setOpen(false)}>
                  Login
                </Link>
                <Link to="/register" className="btn-primary w-full justify-center" onClick={() => setOpen(false)}>
                  Get Started
                </Link>
              </div>
            )}
          </div>
        </div>
      )}
    </header>
  );
}
