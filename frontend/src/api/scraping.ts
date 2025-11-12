import apiClient from './client'

export interface ScrapingJob {
  id: number
  source: string
  status: string
  total_listings_found: number
  listings_scraped: number
  listings_failed: number
  created_at: string
}

export interface ScrapingJobRequest {
  source: string
  search_query?: Record<string, any>
}

export const scrapingApi = {
  createJob: async (request: ScrapingJobRequest): Promise<ScrapingJob> => {
    const response = await apiClient.post('/scraping/jobs', request)
    return response.data
  },
  
  getJobs: async (source?: string, status?: string): Promise<ScrapingJob[]> => {
    const response = await apiClient.get('/scraping/jobs', {
      params: { source, status }
    })
    return response.data
  },
  
  getJob: async (id: number): Promise<ScrapingJob> => {
    const response = await apiClient.get(`/scraping/jobs/${id}`)
    return response.data
  },
}

