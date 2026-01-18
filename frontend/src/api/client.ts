import axios from 'axios'
import type { 
  Job, 
  Dataset, 
  DatasetPreview, 
  Recipe, 
  IngestRequest,
  QualityReport 
} from '../types'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: `${API_BASE_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Jobs API
export const jobsApi = {
  create: async (request: IngestRequest): Promise<{ job_id: string }> => {
    const response = await apiClient.post('/jobs/ingest', request)
    return response.data
  },

  get: async (jobId: string): Promise<Job> => {
    const response = await apiClient.get(`/jobs/${jobId}`)
    return response.data
  },

  list: async (skip = 0, limit = 100): Promise<Job[]> => {
    const response = await apiClient.get('/jobs', {
      params: { skip, limit }
    })
    return response.data
  },

  getPreview: async (jobId: string, limit = 100): Promise<DatasetPreview> => {
    const response = await apiClient.get(`/jobs/${jobId}/preview`, {
      params: { limit }
    })
    return response.data
  },
}

// Datasets API
export const datasetsApi = {
  list: async (skip = 0, limit = 100): Promise<Dataset[]> => {
    const response = await apiClient.get('/datasets', {
      params: { skip, limit }
    })
    return response.data
  },

  get: async (datasetId: string): Promise<Dataset> => {
    const response = await apiClient.get(`/datasets/${datasetId}`)
    return response.data
  },

  getSample: async (datasetId: string, limit = 100): Promise<DatasetPreview> => {
    const response = await apiClient.get(`/datasets/${datasetId}/sample`, {
      params: { limit }
    })
    return response.data
  },

  download: async (datasetId: string, format: 'csv' | 'parquet'): Promise<Blob> => {
    const response = await apiClient.get(`/datasets/${datasetId}/download`, {
      params: { fmt: format },
      responseType: 'blob'
    })
    return response.data
  },
}

// Recipes API
export const recipesApi = {
  get: async (recipeId: string): Promise<Recipe> => {
    const response = await apiClient.get(`/recipes/${recipeId}`)
    return response.data
  },

  update: async (recipeId: string, yamlText: string): Promise<Recipe> => {
    const response = await apiClient.put(`/recipes/${recipeId}`, yamlText, {
      headers: { 'Content-Type': 'text/plain' }
    })
    return response.data
  },
}

// WebSocket connection for job updates
export const createJobWebSocket = (jobId: string, onMessage: (data: any) => void) => {
  const wsUrl = `${API_BASE_URL.replace('http', 'ws')}/api/stream/jobs/${jobId}`
  const ws = new WebSocket(wsUrl)
  
  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      onMessage(data)
    } catch (error) {
      console.error('Failed to parse WebSocket message:', error)
    }
  }
  
  ws.onerror = (error) => {
    console.error('WebSocket error:', error)
  }
  
  return ws
}