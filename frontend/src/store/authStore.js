import { create } from 'zustand';

export const useAuthStore = create((set) => ({
  user: null,
  token: localStorage.getItem('access_token') || null,
  refreshToken: localStorage.getItem('refresh_token') || null,
  isLoading: false,
  error: null,

  setUser: (user) => set({ user }),

  setToken: (token) => {
    localStorage.setItem('access_token', token);
    set({ token });
  },

  setRefreshToken: (refreshToken) => {
    localStorage.setItem('refresh_token', refreshToken);
    set({ refreshToken });
  },

  logout: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    set({ token: null, refreshToken: null, user: null });
  },

  login: async (email, password) => {
    set({ isLoading: true, error: null });
    try {
      const response = await fetch('http://localhost:8000/api/v1/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Login failed');
      }

      const data = await response.json();
      const token = data.data?.access_token || data.data?.token;
      const refreshToken = data.data?.refresh_token;

      if (token) {
        localStorage.setItem('access_token', token);
        if (refreshToken) localStorage.setItem('refresh_token', refreshToken);
        set({
          token,
          refreshToken: refreshToken || null,
          isLoading: false,
        });
      }
    } catch (error) {
      const message = error.message || 'Login failed';
      set({ error: message, isLoading: false });
      throw error;
    }
  },

  register: async (email, password, fullName, phone) => {
    set({ isLoading: true, error: null });
    try {
      const response = await fetch('http://localhost:8000/api/v1/auth/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email,
          password,
          full_name: fullName,
          phone,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Registration failed');
      }

      const data = await response.json();
      const token = data.data?.access_token || data.data?.token;
      const refreshToken = data.data?.refresh_token;

      if (token) {
        localStorage.setItem('access_token', token);
        if (refreshToken) localStorage.setItem('refresh_token', refreshToken);
        set({
          token,
          refreshToken: refreshToken || null,
          isLoading: false,
        });
      }
    } catch (error) {
      const message = error.message || 'Registration failed';
      set({ error: message, isLoading: false });
      throw error;
    }
  },
}));
