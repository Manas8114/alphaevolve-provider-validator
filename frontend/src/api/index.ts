import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('auth_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

// Types
export interface ValidationRequest {
  providers: any[]
  options: {
    mode: 'mock' | 'api'
    confidence_threshold: number
    max_retries: number
  }
}

export interface ValidationResponse {
  runId: string
  status: string
  message: string
}

export interface ProviderData {
  id: string
  name: string
  npi: string
  specialty: string
  address: {
    street: string
    city: string
    state: string
    zip: string
  }
  contact: {
    phone: string
    email: string
    website: string
  }
  confidence: number
  status: string
  validationResults: any[]
}

export interface MetricsData {
  totalProviders: number
  validatedProviders: number
  flaggedProviders: number
  averageConfidence: number
  processingSpeed: number
  accuracy: number
  uptime: number
}

// API Functions
export const validationApi = {
  // Start validation run
  startValidation: async (data: ValidationRequest): Promise<ValidationResponse> => {
    const response = await api.post('/validation/start', data)
    return response.data
  },

  // Get validation status
  getValidationStatus: async (runId: string) => {
    const response = await api.get(`/validation/${runId}/status`)
    return response.data
  },

  // Pause validation
  pauseValidation: async (runId: string) => {
    const response = await api.post(`/validation/${runId}/pause`)
    return response.data
  },

  // Resume validation
  resumeValidation: async (runId: string) => {
    const response = await api.post(`/validation/${runId}/resume`)
    return response.data
  },

  // Stop validation
  stopValidation: async (runId: string) => {
    const response = await api.post(`/validation/${runId}/stop`)
    return response.data
  },

  // Get providers
  getProviders: async (params?: {
    status?: string
    page?: number
    limit?: number
    search?: string
  }) => {
    const response = await api.get('/providers', { params })
    return response.data
  },

  // Get provider details
  getProvider: async (id: string) => {
    const response = await api.get(`/providers/${id}`)
    return response.data
  },

  // Get metrics
  getMetrics: async (): Promise<MetricsData> => {
    const response = await api.get('/metrics')
    return response.data
  },

  // Get validation history
  getValidationHistory: async (params?: {
    page?: number
    limit?: number
    startDate?: string
    endDate?: string
  }) => {
    const response = await api.get('/validation/history', { params })
    return response.data
  },

  // Download report
  downloadReport: async (runId: string, format: 'pdf' | 'csv' | 'json') => {
    const response = await api.get(`/validation/${runId}/report`, {
      params: { format },
      responseType: 'blob'
    })
    return response.data
  },

  // Upload file
  uploadFile: async (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    
    const response = await api.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },

  // Get system status
  getSystemStatus: async () => {
    const response = await api.get('/system/status')
    return response.data
  },

  // Get agent status
  getAgentStatus: async () => {
    const response = await api.get('/agents/status')
    return response.data
  },

  // Update settings
  updateSettings: async (settings: any) => {
    const response = await api.put('/settings', settings)
    return response.data
  },

  // Get settings
  getSettings: async () => {
    const response = await api.get('/settings')
    return response.data
  },
}

export default api
