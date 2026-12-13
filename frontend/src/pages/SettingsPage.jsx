import React, { useState } from 'react';
import { ShieldCheck, KeyRound, CheckCircle2, AlertCircle } from 'lucide-react';
import DashboardLayout from '../layouts/DashboardLayout';
import { authAPI, getApiErrorMessage } from '../services/api';

export default function SettingsPage() {
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmNew, setConfirmNew] = useState('');
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const handlePasswordChange = async (e) => {
    e.preventDefault();
    setMessage('');
    setError('');
    if (newPassword !== confirmNew) {
      setError('New password and confirmation do not match.');
      return;
    }
    setSaving(true);
    try {
      await authAPI.updateProfile({
        current_password: currentPassword,
        new_password: newPassword,
      });
      setMessage('Password updated successfully.');
      setCurrentPassword('');
      setNewPassword('');
      setConfirmNew('');
    } catch (err) {
      setError(getApiErrorMessage(err, 'Unable to change password.'));
    } finally {
      setSaving(false);
    }
  };

  return (
    <DashboardLayout title="Settings" subtitle="Account security and data privacy controls">
      <div className="mx-auto max-w-2xl space-y-6">
        <div className="card-surface p-6">
          <div className="mb-4 flex items-center gap-2">
            <KeyRound className="h-5 w-5 text-brand-purple" />
            <h2 className="text-base font-bold text-navy-900">Change Password</h2>
          </div>

          {message && (
            <div className="mb-4 flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-2.5 text-xs font-medium text-emerald-700">
              <CheckCircle2 className="h-4 w-4" />
              <span>{message}</span>
            </div>
          )}
          {error && (
            <div className="mb-4 flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-2.5 text-xs font-medium text-rose-700">
              <AlertCircle className="h-4 w-4" />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handlePasswordChange} className="space-y-4">
            <div>
              <label className="mb-1.5 block text-xs font-semibold uppercase text-slate-600">
                Current Password
              </label>
              <input
                type="password"
                required
                className="input-field"
                value={currentPassword}
                onChange={(e) => setCurrentPassword(e.target.value)}
              />
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-semibold uppercase text-slate-600">New Password</label>
              <input
                type="password"
                required
                minLength={8}
                className="input-field"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
              />
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-semibold uppercase text-slate-600">
                Confirm New Password
              </label>
              <input
                type="password"
                required
                className="input-field"
                value={confirmNew}
                onChange={(e) => setConfirmNew(e.target.value)}
              />
            </div>
            <button type="submit" disabled={saving} className="btn-primary">
              {saving ? 'Updating...' : 'Update Password'}
            </button>
          </form>
        </div>

        <div className="card-surface p-6">
          <div className="mb-3 flex items-center gap-2">
            <ShieldCheck className="h-5 w-5 text-emerald-600" />
            <h2 className="text-base font-bold text-navy-900">Privacy &amp; Data Processing Notice</h2>
          </div>
          <ul className="space-y-2 text-xs leading-relaxed text-slate-600">
            <li>
              • <strong>Data Ownership:</strong> Your uploaded resumes, extracted profiles, job descriptions, analysis
              reports, and learning progress are scoped strictly to your authenticated account.
            </li>
            <li>
              • <strong>AI Processing:</strong> When AI explanations, suggestions, or learning roadmaps are requested,
              relevant resume excerpts and job requirements are sent securely from the backend server to Google Gemini
              using server-side environment credentials—never from your browser.
            </li>
            <li>
              • <strong>Transparent Scoring:</strong> Compatibility scores are computed using deterministic NLP skill
              matching and semantic similarity without artificial inflation.
            </li>
          </ul>
        </div>
      </div>
    </DashboardLayout>
  );
}
