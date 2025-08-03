import axios, { AxiosInstance, AxiosResponse } from 'axios';

// Create axios instance
const api: AxiosInstance = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000',
  timeout: 10000,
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
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors
api.interceptors.response.use(
  (response: AxiosResponse) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: async (username: string, password: string) => {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    
    const response = await api.post('/api/auth/login', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    
    const { access_token } = response.data;
    const userResponse = await api.get('/api/auth/me');
    
    return {
      user: userResponse.data,
      token: access_token,
    };
  },

  register: async (email: string, username: string, password: string) => {
    const response = await api.post('/api/auth/register', {
      email,
      username,
      password,
    });
    
    const { access_token } = response.data;
    const userResponse = await api.get('/api/auth/me');
    
    return {
      user: userResponse.data,
      token: access_token,
    };
  },

  getCurrentUser: async () => {
    const response = await api.get('/api/auth/me');
    return response.data;
  },

  updateUser: async (userData: any) => {
    const response = await api.put('/api/auth/me', userData);
    return response.data;
  },
};

// Scan API
export const scanAPI = {
  createScan: async (file: File, storeName?: string, location?: string, confidenceThreshold = 0.5) => {
    const formData = new FormData();
    formData.append('file', file);
    if (storeName) formData.append('store_name', storeName);
    if (location) formData.append('location', location);
    formData.append('confidence_threshold', confidenceThreshold.toString());
    
    const response = await api.post('/api/scans/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  getUserScans: async (skip = 0, limit = 20) => {
    const response = await api.get('/api/scans/', {
      params: { skip, limit },
    });
    return response.data;
  },

  getScanDetails: async (scanId: number) => {
    const response = await api.get(`/api/scans/${scanId}`);
    return response.data;
  },

  getScanItems: async (scanId: number) => {
    const response = await api.get(`/api/scans/${scanId}/items`);
    return response.data;
  },

  deleteScan: async (scanId: number) => {
    const response = await api.delete(`/api/scans/${scanId}`);
    return response.data;
  },

  getScanStats: async (days = 30) => {
    const response = await api.get('/api/scans/stats/summary', {
      params: { days },
    });
    return response.data;
  },

  getRecentTrends: async (days = 7) => {
    const response = await api.get('/api/scans/recent/trends', {
      params: { days },
    });
    return response.data;
  },

  updateScanDetails: async (scanId: number, storeName?: string, location?: string) => {
    const response = await api.put(`/api/scans/${scanId}/update`, {
      store_name: storeName,
      location,
    });
    return response.data;
  },
};

// Items API
export const itemsAPI = {
  getItems: async (skip = 0, limit = 100, category?: string, search?: string) => {
    const response = await api.get('/api/items/', {
      params: { skip, limit, category, search },
    });
    return response.data;
  },

  getCategories: async () => {
    const response = await api.get('/api/items/categories');
    return response.data;
  },

  getItem: async (itemId: number) => {
    const response = await api.get(`/api/items/${itemId}`);
    return response.data;
  },

  createItem: async (itemData: any) => {
    const response = await api.post('/api/items/', itemData);
    return response.data;
  },

  updateItem: async (itemId: number, itemData: any) => {
    const response = await api.put(`/api/items/${itemId}`, itemData);
    return response.data;
  },

  deleteItem: async (itemId: number) => {
    const response = await api.delete(`/api/items/${itemId}`);
    return response.data;
  },

  getItemPriceHistory: async (itemId: number, skip = 0, limit = 100) => {
    const response = await api.get(`/api/items/${itemId}/price-history`, {
      params: { skip, limit },
    });
    return response.data;
  },

  addPriceHistory: async (itemId: number, priceData: any) => {
    const response = await api.post(`/api/items/${itemId}/price`, priceData);
    return response.data;
  },

  getSearchSuggestions: async (query: string, limit = 10) => {
    const response = await api.get('/api/items/search/suggestions', {
      params: { query, limit },
    });
    return response.data;
  },

  getItemsOverview: async () => {
    const response = await api.get('/api/items/stats/overview');
    return response.data;
  },
};

// Detection API
export const detectionAPI = {
  detectItems: async (file: File, confidenceThreshold = 0.5) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('confidence_threshold', confidenceThreshold.toString());
    
    const response = await api.post('/api/detect', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  analyzeBatch: async (files: File[], confidenceThreshold = 0.5) => {
    const formData = new FormData();
    files.forEach((file) => {
      formData.append('files', file);
    });
    formData.append('confidence_threshold', confidenceThreshold.toString());
    
    const response = await api.post('/api/analyze-batch', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  getModelStatus: async () => {
    const response = await api.get('/api/models/status');
    return response.data;
  },
};

// Health check
export const healthAPI = {
  checkHealth: async () => {
    const response = await api.get('/health');
    return response.data;
  },
};

export default api; 