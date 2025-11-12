import apiClient from './client'

export interface ProForma {
  id: number
  deal_id: number
  noi?: number
  cap_rate?: number
  irr?: number
  cash_on_cash_return?: number
  net_present_value?: number
  projection_years: number
  income_statement?: any[]
  expense_statement?: any[]
  cash_flow_statement?: any[]
  assumptions?: Record<string, any>
}

export interface ProFormaAssumptions {
  income_growth_rate?: number
  expense_growth_rate?: number
  vacancy_rate?: number
  cap_ex_rate?: number
  discount_rate?: number
  loan_amount?: number
  interest_rate?: number
  loan_term_years?: number
}

export const proformaApi = {
  generate: async (
    dealId: number,
    projectionYears: number = 10,
    assumptions?: ProFormaAssumptions
  ): Promise<ProForma> => {
    const response = await apiClient.post(`/proforma/generate/${dealId}`, assumptions, {
      params: { projection_years: projectionYears }
    })
    return response.data
  },
  
  get: async (dealId: number): Promise<ProForma> => {
    const response = await apiClient.get(`/proforma/${dealId}`)
    return response.data
  },
  
  export: (dealId: number, format: 'pdf' | 'excel' | 'csv' | 'json') => {
    return `${apiClient.defaults.baseURL}/proforma/${dealId}/export/${format}`
  },
}

