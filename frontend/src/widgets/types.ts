export type AnalyzeRequest = {
  soil_type: string
  soil_ph: number
  temperature_c: number
  humidity_percent: number
  rainfall_mm_per_month: number
  season: string
  location?: string
}

export type AnalyzeResponse = {
  analysis: {
    ph_category: string
    moisture_level: string
    temp_category: string
    humidity_category: string
  }
}

export type RecommendationResponse = {
  recommended_crops: { crop: string; reason: string }[]
  fertilizer: { npk_ratio: string; notes: string }
  irrigation: { method: string; notes: string }
  pest_tips: { tip: string }[]
  yield_prediction: { expected_yield_index: number; tips: string[] }
}

export type AnalyzeAndSaveResponse = {
  id: number
  analysis: AnalyzeResponse['analysis']
  recommendations: RecommendationResponse
}


