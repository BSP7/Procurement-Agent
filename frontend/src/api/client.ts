import axios from 'axios';
import { useAuthStore } from '../store/authStore';

export const apiClient = axios.create({
  baseURL: 'http://localhost:8000/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

apiClient.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token;
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      useAuthStore.getState().logout();
    }
    return Promise.reject(error);
  }
);

export const startWorkflow = async (request: string) => {
  const res = await apiClient.post('/workflows/start', { request });
  return res.data;
};

export const getWorkflows = async () => {
  const res = await apiClient.get('/workflows');
  return res.data;
};

export const getWorkflow = async (id: string) => {
  const res = await apiClient.get(`/workflows/${id}`);
  return res.data;
};

export const getWorkflowReport = async (id: string, format: string = 'md') => {
  const res = await apiClient.get(`/workflows/${id}/report?format=${format}`);
  return res.data;
};

export const login = async (username: string, password: string) => {
  const formData = new URLSearchParams();
  formData.append('username', username);
  formData.append('password', password);
  
  const res = await apiClient.post('/token', formData, {
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
    },
  });
  return res.data;
};
