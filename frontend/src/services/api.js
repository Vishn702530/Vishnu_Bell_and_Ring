import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

console.log('API Base URL:', API_BASE_URL);

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;

// Auth API
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (email, password) => api.post('/auth/login', { email, password }),
  logout: () => api.post('/auth/logout'),
  refreshToken: (refreshToken) => api.post('/auth/refresh', { refresh_token: refreshToken }),
  getCurrentUser: () => api.get('/auth/me'),
};

// Birth Details API
export const birthDetailsAPI = {
  create: (userId, data) => api.post(`/users/${userId}/birth-details`, data),
  getAll: (userId, page = 1, pageSize = 10) =>
    api.get(`/users/${userId}/birth-details?page=${page}&page_size=${pageSize}`),
  getOne: (detailId) => api.get(`/birth-details/${detailId}`),
  update: (detailId, data) => api.put(`/birth-details/${detailId}`, data),
  delete: (detailId) => api.delete(`/birth-details/${detailId}`),
};

// Horoscope API
export const horoscopeAPI = {
  generate: (data) => api.post('/horoscope/generate', data),
  getOne: (horoscopeId) => api.get(`/horoscope/${horoscopeId}`),
  getHistory: (userId, page = 1, pageSize = 10) =>
    api.get(`/users/${userId}/horoscope/history?page=${page}&page_size=${pageSize}`),
};
