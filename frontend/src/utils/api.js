import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';

// Create axios instance
const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Request interceptor to add auth token
api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('token');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => Promise.reject(error)
);

// Response interceptor to handle errors
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            // Token expired or invalid
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            window.location.href = '/login';
        }
        return Promise.reject(error);
    }
);

// Auth API
export const authAPI = {
    register: (data) => api.post('/auth/register', data),
    login: (data) => api.post('/auth/login', data),
    getProfile: () => api.get('/auth/profile'),
    updateProfile: (data) => api.put('/auth/profile', data),
};

// Jobs API
export const jobsAPI = {
    getAll: (params) => api.get('/jobs', { params }),
    getById: (id) => api.get(`/jobs/${id}`),
    create: (data) => api.post('/jobs', data),
    update: (id, data) => api.put(`/jobs/${id}`, data),
    delete: (id) => api.delete(`/jobs/${id}`),
};

// Resumes API
export const resumesAPI = {
    upload: (formData) => api.post('/resumes/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
    }),
    getById: (id) => api.get(`/resumes/${id}`),
    getAnalysis: (id) => api.get(`/resumes/${id}/analysis`),
    getMyResumes: () => api.get('/resumes/my-resumes'),
    delete: (id) => api.delete(`/resumes/${id}`),
};

// Matching API
export const matchingAPI = {
    matchResumeToJob: (data) => api.post('/match', data),
    getRankedCandidates: (jobId) => api.get(`/match/jobs/${jobId}/candidates`),
    getScoreBreakdown: (resumeId, jobId) => api.get(`/match/candidates/${resumeId}/score-breakdown`, {
        params: { job_id: jobId },
    }),
    bulkMatch: (data) => api.post('/match/bulk-match', data),
};

// Interview API
export const interviewAPI = {
    generate: (data) => api.post('/interview/generate', data),
    getById: (id) => api.get(`/interview/${id}`),
    submitFeedback: (id, data) => api.post(`/interview/${id}/feedback`, data),
    getResumeInterviews: (resumeId) => api.get(`/interview/resume/${resumeId}`),
};

export default api;
