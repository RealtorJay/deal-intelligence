import apiClient from './client'

export interface ScoringResult {
  id: number
  deal_id: number
  criteria_id: number
  total_score: number
  score_percentage: number
  recommendation?: string
  breakdown?: Record<string, any>
  strengths?: string[]
  weaknesses?: string[]
}

export const scoringApi = {
  scoreDeal: async (dealId: number, criteriaId?: number): Promise<ScoringResult> => {
    const response = await apiClient.post(`/scoring/score/${dealId}`, null, {
      params: criteriaId ? { criteria_id: criteriaId } : {}
    })
    return response.data
  },
  
  getResults: async (dealId: number): Promise<ScoringResult[]> => {
    const response = await apiClient.get(`/scoring/results/${dealId}`)
    return response.data
  },
  
  batchScore: async (dealIds: number[], criteriaId?: number): Promise<ScoringResult[]> => {
    const response = await apiClient.post('/scoring/batch', dealIds, {
      params: criteriaId ? { criteria_id: criteriaId } : {}
    })
    return response.data
  },
}

