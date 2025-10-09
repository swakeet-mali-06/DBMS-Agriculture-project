import axios from 'axios'
import type { AnalyzeRequest, AnalyzeResponse, RecommendationResponse, AnalyzeAndSaveResponse } from './types'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export async function postAnalyze(payload: AnalyzeRequest) {
  const { data } = await axios.post<AnalyzeResponse>(`${API_BASE}/analyze`, payload)
  return data
}

export async function postRecommendations(payload: AnalyzeRequest) {
  const { data } = await axios.post<RecommendationResponse>(`${API_BASE}/recommendations`, payload)
  return data
}

export async function postAnalyzeAndSave(payload: AnalyzeRequest) {
  const { data } = await axios.post<AnalyzeAndSaveResponse>(`${API_BASE}/analyze-and-save`, payload)
  return data
}


