import apiClient from './client'

export interface Deal {
  id: number
  source: string
  source_id?: string
  title?: string
  address?: string
  city?: string
  state?: string
  property_type?: string
  asking_price?: number
  cap_rate?: number
  noi?: number
  square_feet?: number
  created_at?: string
}

export interface DealFilters {
  source?: string
  city?: string
  state?: string
  property_type?: string
  min_price?: number
  max_price?: number
  skip?: number
  limit?: number
}

export const dealsApi = {
  getDeals: async (filters?: DealFilters): Promise<Deal[]> => {
    const response = await apiClient.get('/deals', { params: filters })
    return response.data
  },
  
  getDeal: async (id: number): Promise<Deal> => {
    const response = await apiClient.get(`/deals/${id}`)
    return response.data
  },
  
  deleteDeal: async (id: number): Promise<void> => {
    await apiClient.delete(`/deals/${id}`)
  },
}

