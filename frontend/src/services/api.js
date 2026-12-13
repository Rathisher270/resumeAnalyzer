import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('resumeiq_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      const isAuthRoute = error.config?.url?.includes('/auth/login') || error.config?.url?.includes('/auth/register');
      if (!isAuthRoute) {
        localStorage.removeItem('resumeiq_token');
        localStorage.removeItem('resumeiq_user');
      }
    }
    return Promise.reject(error);
  }
);

export function getApiErrorMessage(err, fallback = 'Something went wrong. Please try again.') {
  if (err?.response?.data?.error) {
    return err.response.data.error;
  }
  if (err?.code === 'ECONNABORTED') {
    return 'Request timed out. Please try again.';
  }
  if (err?.message === 'Network Error') {
    return 'Unable to connect to the ResumeIQ server. Please ensure the backend is running.';
  }
  return fallback;
}

export const authAPI = {
  register: (payload) => api.post('/auth/register', payload),
  login: (payload) => api.post('/auth/login', payload),
  logout: () => api.post('/auth/logout'),
  getProfile: () => api.get('/auth/profile'),
  updateProfile: (payload) => api.patch('/auth/profile', payload),
};

export const resumeAPI = {
  upload: (file, onUploadProgress, parentResumeId = null) => {
    const formData = new FormData();
    formData.append('file', file);
    if (parentResumeId) {
      formData.append('parent_resume_id', String(parentResumeId));
    }
    return api.post('/resume/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress,
    });
  },
  history: () => api.get('/resume/history'),
  getById: (id) => api.get(`/resume/${id}`),
  deleteById: (id) => api.delete(`/resume/${id}`),
};

export const jdAPI = {
  create: (payload) => api.post('/job-description', payload),
  history: () => api.get('/job-description/history'),
  getById: (id) => api.get(`/job-description/${id}`),
};

export const analysisAPI = {
  analyze: (payload) => api.post('/analyze', payload),
  history: () => api.get('/analysis/history'),
  getById: (id) => api.get(`/analysis/${id}`),
  compare: (payload) => api.post('/analysis/compare', payload),
  comparisons: () => api.get('/analysis/comparisons'),
  getComparisonById: (id) => api.get(`/analysis/compare/${id}`),
};

export const recommendationsAPI = {
  generate: (analysisId, forceRefresh = false) =>
    api.post('/recommendations/generate', {
      analysis_id: analysisId,
      force_refresh: forceRefresh,
    }),
  getByAnalysisId: (analysisId) => api.get(`/recommendations/${analysisId}`),
};

export const learningAPI = {
  generate: (analysisId, forceRefresh = false) =>
    api.post('/learning/generate', {
      analysis_id: analysisId,
      force_refresh: forceRefresh,
    }),
  history: () => api.get('/learning/history'),
  getByAnalysisId: (analysisId) => api.get(`/learning/by-analysis/${analysisId}`),
  getById: (roadmapId) => api.get(`/learning/${roadmapId}`),
  updateProgress: (itemId, completionStatus) =>
    api.patch('/learning/progress', {
      item_id: itemId,
      completion_status: completionStatus,
    }),
};

export const reportAPI = {
  downloadPdf: (analysisId) =>
    api.get(`/report/${analysisId}/pdf`, {
      responseType: 'blob',
    }),
};

export default api;
