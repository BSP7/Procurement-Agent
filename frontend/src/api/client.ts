import axios from 'axios';

export const apiClient = axios.create({
  baseURL: 'http://localhost:8000/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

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
