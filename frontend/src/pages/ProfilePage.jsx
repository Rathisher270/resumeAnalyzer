import React, { useState } from 'react';
import { CheckCircle2, AlertCircle, User } from 'lucide-react';
import DashboardLayout from '../layouts/DashboardLayout';
import { useAuth } from '../context/AuthContext';
import { authAPI, getApiErrorMessage } from '../services/api';

export default function ProfilePage() {
  const { user, updateUserState } = useAuth();
  const [form, setForm] = useState({
    full_name: user?.full_name || '',
    target_role: user?.target_role || '',
    experience_level: user?.experience_level || 'fresher',
  });
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const handleSave = async (e) => {
    e.preventDefault();
    setMessage('');
    setError('');
    setSaving(true);
    try {
      const { data } = await authAPI.updateProfile(form);
      updateUserState(data.user);
      setMessage('Profile updated successfully.');
    } catch (err) {
      setError(getApiErrorMessage(err, 'Failed to update profile.'));
    } finally {
      setSaving(false);
    }
  };

  return (
    <DashboardLayout title="Profile" subtitle="Manage your candidate profile and career preferences">
      <div className="mx-auto max-w-2xl card-surface p-6">
        <div className="mb-6 flex items-center gap-4">
          <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-navy-800 to-brand-purple text-xl font-bold text-white">
            {user?.full_name?.[0]?.toUpperCase() || <User />}
          </div>
          <div>
            <h2 className="text-lg font-bold text-navy-900">{user?.full_name}</h2>
            <p className="text-xs text-slate-500">{user?.email}</p>
          </div>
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

        <form onSubmit={handleSave} className="space-y-4">
          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase text-slate-600">Full Name</label>
            <input
              type="text"
              required
              className="input-field"
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
            />
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase text-slate-600">Target Role</label>
            <input
              type="text"
              className="input-field"
              placeholder="e.g., Full-Stack Python Developer"
              value={form.target_role}
              onChange={(e) => setForm({ ...form, target_role: e.target.value })}
            />
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase text-slate-600">Experience Level</label>
            <select
              className="input-field"
              value={form.experience_level}
              onChange={(e) => setForm({ ...form, experience_level: e.target.value })}
            >
              <option value="fresher">Student / Fresher</option>
              <option value="junior">Junior (0-2 years)</option>
              <option value="mid">Mid-Level</option>
              <option value="senior">Senior</option>
            </select>
          </div>
          <button type="submit" disabled={saving} className="btn-primary">
            {saving ? 'Saving...' : 'Save Profile Changes'}
          </button>
        </form>
      </div>
    </DashboardLayout>
  );
}
