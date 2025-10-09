import axios from 'axios'
import type { AnalyzeRequest, AnalyzeResponse, RecommendationResponse, AnalyzeAndSaveResponse } from './types'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

// Legacy API functions (for backward compatibility)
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

// New enhanced API functions
export interface FarmerCreate {
  name: string
  email: string
  password: string
  location?: string
  contact_no?: string
}

export interface FarmerLogin {
  email: string
  password: string
}

export interface FarmerResponse {
  farmer_id: number
  name: string
  email: string
  location?: string
  contact_no?: string
  created_at: string
}

export interface SoilDataCreate {
  farmer_id: number
  soil_type: string
  ph_value: number
  temperature: number
  humidity: number
  rainfall: number
  season: string
}

export interface CropInfoResponse {
  crop_id: number
  crop_name: string
  ideal_ph_min: number
  ideal_ph_max: number
  ideal_temp_min: number
  ideal_temp_max: number
  soil_type: string
  season: string
  water_requirements?: string
  growth_period_days?: number
}

export interface FertilizerResponse {
  fert_id: number
  fert_name: string
  nitrogen_ratio: number
  phosphorus_ratio: number
  potassium_ratio: number
  description?: string
  application_method?: string
}

export interface CropRecommendationResponse {
  rec_id: number
  soil_id: number
  crop_name: string
  fertilizer?: string
  irrigation_method?: string
  yield_prediction?: number
  confidence_score?: number
  created_at: string
}

export interface FarmerDashboardSummary {
  farmer_id: number
  farmer_name: string
  location?: string
  total_soil_analyses: number
  total_recommendations: number
  avg_yield_prediction?: number
  last_analysis_date?: string
}

// Farmer API functions
export async function registerFarmer(farmer: FarmerCreate) {
  const { data } = await axios.post<FarmerResponse>(`${API_BASE}/api/farmers/register`, farmer)
  return data
}

export async function loginFarmer(credentials: FarmerLogin) {
  const { data } = await axios.post<{access_token: string, token_type: string, farmer: FarmerResponse}>(`${API_BASE}/api/farmers/login`, credentials)
  return data
}

export async function getCurrentFarmer(token: string) {
  const { data } = await axios.get<FarmerResponse>(`${API_BASE}/api/farmers/me`, {
    headers: { Authorization: `Bearer ${token}` }
  })
  return data
}

export async function getFarmerDashboard(farmerId: number) {
  const { data } = await axios.get<FarmerDashboardSummary>(`${API_BASE}/api/farmers/${farmerId}/dashboard`)
  return data
}

export async function getFarmerHistory(farmerId: number, limit = 10) {
  const { data } = await axios.get(`${API_BASE}/api/farmers/${farmerId}/history?limit=${limit}`)
  return data
}

// Soil Data API functions
export async function addSoilData(soilData: SoilDataCreate) {
  const { data } = await axios.post(`${API_BASE}/api/soil/add`, soilData)
  return data
}

export async function getSoilDataByFarmer(farmerId: number, limit = 10) {
  const { data } = await axios.get(`${API_BASE}/api/soil/${farmerId}?limit=${limit}`)
  return data
}

export async function getSoilDataById(soilId: number) {
  const { data } = await axios.get(`${API_BASE}/api/soil/entry/${soilId}`)
  return data
}

// Crop API functions
export async function getAllCrops() {
  const { data } = await axios.get<CropInfoResponse[]>(`${API_BASE}/api/crops/all`)
  return data
}

export async function getAllRecommendations(limit = 50) {
  const { data } = await axios.get<CropRecommendationResponse[]>(`${API_BASE}/api/crops/recommendations?limit=${limit}`)
  return data
}

export async function getRecommendationsBySoilId(soilId: number) {
  const { data } = await axios.get<CropRecommendationResponse[]>(`${API_BASE}/api/crops/recommendations/${soilId}`)
  return data
}

export async function analyzeAndRecommendCrops(request: AnalyzeRequest, farmerId: number) {
  const { data } = await axios.post(`${API_BASE}/api/crops/analyze-and-recommend?farmer_id=${farmerId}`, request)
  return data
}

export async function getAllFertilizers() {
  const { data } = await axios.get<FertilizerResponse[]>(`${API_BASE}/api/crops/fertilizers`)
  return data
}

export async function getFertilizersByCrop(cropName: string) {
  const { data } = await axios.get<FertilizerResponse[]>(`${API_BASE}/api/crops/fertilizers/crop/${cropName}`)
  return data
}


