import apiClient from './client'

export interface InvestmentCriteria {
  id: number
  name: string
  is_default: number
  min_cap_rate?: number
  max_cap_rate?: number
  min_noi?: number
  preferred_states?: string[]
  preferred_cities?: string[]
  preferred_property_types?: string[]
  preferred_market_trends?: string[]
  min_tenant_quality?: string
  preferred_lease_types?: string[]
  min_debt_service_coverage?: number
  description?: string
}

export interface InvestmentCriteriaCreate {
  name: string
  is_default?: boolean
  description?: string
  min_cap_rate?: number
  max_cap_rate?: number
  cap_rate_weight?: number
  min_noi?: number
  noi_weight?: number
  preferred_states?: string[]
  preferred_cities?: string[]
  location_weight?: number
  preferred_property_types?: string[]
  property_type_weight?: number
  preferred_market_trends?: string[]
  market_trend_weight?: number
  min_tenant_quality?: string
  tenant_quality_weight?: number
  preferred_lease_types?: string[]
  lease_type_weight?: number
  min_debt_service_coverage?: number
  debt_service_coverage_weight?: number
  min_square_feet?: number
  max_square_feet?: number
  min_occupancy_rate?: number
}

export const criteriaApi = {
  getAll: async (): Promise<InvestmentCriteria[]> => {
    const response = await apiClient.get('/investment-criteria')
    return response.data
  },
  
  get: async (id: number): Promise<InvestmentCriteria> => {
    const response = await apiClient.get(`/investment-criteria/${id}`)
    return response.data
  },
  
  create: async (data: InvestmentCriteriaCreate): Promise<InvestmentCriteria> => {
    const response = await apiClient.post('/investment-criteria', data)
    return response.data
  },
  
  update: async (id: number, data: InvestmentCriteriaCreate): Promise<InvestmentCriteria> => {
    const response = await apiClient.put(`/investment-criteria/${id}`, data)
    return response.data
  },
  
  delete: async (id: number): Promise<void> => {
    await apiClient.delete(`/investment-criteria/${id}`)
  },
}

