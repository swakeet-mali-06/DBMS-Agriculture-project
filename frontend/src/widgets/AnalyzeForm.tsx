import { useState } from 'react'
import { motion } from 'framer-motion'
import { postAnalyze, postRecommendations, postAnalyzeAndSave } from './api'
import type { AnalyzeRequest, AnalyzeResponse, RecommendationResponse, AnalyzeAndSaveResponse } from './types'
import { 
  Droplets, 
  Thermometer, 
  CloudRain, 
  MapPin, 
  Leaf, 
  Loader2,
  RotateCcw,
  Sparkles
} from 'lucide-react'

type Props = {
  onAnalysis: (r: AnalyzeResponse) => void
  onRecommendations: (r: RecommendationResponse) => void
}

const defaultValues: AnalyzeRequest = {
  soil_type: 'Loamy',
  soil_ph: 6.8,
  temperature_c: 28,
  humidity_percent: 65,
  rainfall_mm_per_month: 200,
  season: 'Kharif',
  location: '',
}

const soilTypeOptions = [
  { value: 'Loamy', label: 'Loamy', icon: '🌱', description: 'Balanced soil with good drainage' },
  { value: 'Clay', label: 'Clay', icon: '🟫', description: 'Fine particles, retains water well' },
  { value: 'Sandy', label: 'Sandy', icon: '🟡', description: 'Coarse particles, drains quickly' },
  { value: 'Sandy Loam', label: 'Sandy Loam', icon: '🌾', description: 'Mix of sand and organic matter' },
  { value: 'Clay Loam', label: 'Clay Loam', icon: '🍃', description: 'Rich soil with good structure' },
  { value: 'Silty Loam', label: 'Silty Loam', icon: '🌿', description: 'Fine particles, fertile soil' },
]

const seasonOptions = [
  { value: 'Kharif', label: 'Kharif', description: 'Monsoon season (June-October)' },
  { value: 'Rabi', label: 'Rabi', description: 'Winter season (October-March)' },
  { value: 'Zaid', label: 'Zaid', description: 'Summer season (March-June)' },
]

export function AnalyzeForm({ onAnalysis, onRecommendations }: Props) {
  const [form, setForm] = useState<AnalyzeRequest>(defaultValues)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setLoading(true)
    setError(null)
    try {
      const combined = await postAnalyzeAndSave(form)
      onAnalysis({ analysis: combined.analysis })
      onRecommendations(combined.recommendations)
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Request failed')
    } finally {
      setLoading(false)
    }
  }

  function update<K extends keyof AnalyzeRequest>(key: K, value: AnalyzeRequest[K]) {
    setForm(prev => ({ ...prev, [key]: value }))
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      {/* Header */}
      <div className="relative mb-8">
        <div className="absolute inset-0 bg-gradient-to-r from-primary-500/10 to-primary-600/10 rounded-2xl"></div>
        <div className="relative bg-gradient-to-r from-primary-500 to-primary-600 rounded-2xl p-6 text-white">
          <div className="flex items-center gap-3 mb-3">
            <div className="h-12 w-12 rounded-xl bg-white/20 flex items-center justify-center">
              <Sparkles className="h-6 w-6" />
            </div>
            <div>
              <h2 className="text-2xl font-poppins font-bold">Soil & Environmental Analysis</h2>
              <p className="text-white/90">Get AI-powered insights for your farming decisions</p>
            </div>
          </div>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Soil Type Selection */}
        <div className="space-y-3">
          <label className="flex items-center gap-2 text-dark-600 font-medium">
            <Droplets className="h-5 w-5 text-primary-600" />
            Soil Type
          </label>
          <div className="grid grid-cols-2 gap-3">
            {soilTypeOptions.map((option) => (
              <motion.button
                key={option.value}
                type="button"
                onClick={() => update('soil_type', option.value)}
                className={`p-4 rounded-xl border-2 transition-all duration-200 text-left ${
                  form.soil_type === option.value
                    ? 'border-primary-500 bg-primary-50 shadow-soft'
                    : 'border-gray-200 bg-white hover:border-primary-300 hover:shadow-soft'
                }`}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
              >
                <div className="flex items-center gap-3 mb-2">
                  <span className="text-2xl">{option.icon}</span>
                  <span className="font-medium text-dark-600">{option.label}</span>
                </div>
                <p className="text-sm text-dark-400">{option.description}</p>
              </motion.button>
            ))}
          </div>
        </div>

        {/* Environmental Parameters */}
        <div className="grid md:grid-cols-2 gap-6">
          <div className="space-y-3">
            <label className="flex items-center gap-2 text-dark-600 font-medium">
              <Droplets className="h-5 w-5 text-primary-600" />
              Soil pH Level
            </label>
            <div className="relative">
              <input
                type="number"
                step="0.1"
                min="0"
                max="14"
                value={form.soil_ph}
                onChange={e => update('soil_ph', Number(e.target.value))}
                className="input-field"
                placeholder="6.8"
              />
              <div className="absolute right-4 top-1/2 transform -translate-y-1/2 text-dark-400">
                pH
              </div>
            </div>
            <div className="flex justify-between text-xs text-dark-400">
              <span>Acidic (0-6)</span>
              <span>Neutral (7)</span>
              <span>Alkaline (8-14)</span>
            </div>
          </div>

          <div className="space-y-3">
            <label className="flex items-center gap-2 text-dark-600 font-medium">
              <Thermometer className="h-5 w-5 text-primary-600" />
              Temperature
            </label>
            <div className="relative">
              <input
                type="number"
                value={form.temperature_c}
                onChange={e => update('temperature_c', Number(e.target.value))}
                className="input-field"
                placeholder="28"
              />
              <div className="absolute right-4 top-1/2 transform -translate-y-1/2 text-dark-400">
                °C
              </div>
            </div>
          </div>

          <div className="space-y-3">
            <label className="flex items-center gap-2 text-dark-600 font-medium">
              <CloudRain className="h-5 w-5 text-primary-600" />
              Humidity
            </label>
            <div className="relative">
              <input
                type="number"
                min="0"
                max="100"
                value={form.humidity_percent}
                onChange={e => update('humidity_percent', Number(e.target.value))}
                className="input-field"
                placeholder="65"
              />
              <div className="absolute right-4 top-1/2 transform -translate-y-1/2 text-dark-400">
                %
              </div>
            </div>
          </div>

          <div className="space-y-3">
            <label className="flex items-center gap-2 text-dark-600 font-medium">
              <CloudRain className="h-5 w-5 text-primary-600" />
              Rainfall
            </label>
            <div className="relative">
              <input
                type="number"
                value={form.rainfall_mm_per_month}
                onChange={e => update('rainfall_mm_per_month', Number(e.target.value))}
                className="input-field"
                placeholder="200"
              />
              <div className="absolute right-4 top-1/2 transform -translate-y-1/2 text-dark-400">
                mm/month
              </div>
            </div>
          </div>
        </div>

        {/* Season Selection */}
        <div className="space-y-3">
          <label className="flex items-center gap-2 text-dark-600 font-medium">
            <Leaf className="h-5 w-5 text-primary-600" />
            Growing Season
          </label>
          <div className="grid grid-cols-3 gap-3">
            {seasonOptions.map((option) => (
              <motion.button
                key={option.value}
                type="button"
                onClick={() => update('season', option.value)}
                className={`p-4 rounded-xl border-2 transition-all duration-200 text-center ${
                  form.season === option.value
                    ? 'border-primary-500 bg-primary-50 text-primary-700 shadow-soft'
                    : 'border-gray-200 bg-white text-dark-600 hover:border-primary-300'
                }`}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
              >
                <div className="font-medium mb-1">{option.label}</div>
                <div className="text-xs text-dark-400">{option.description}</div>
              </motion.button>
            ))}
          </div>
        </div>

        {/* Location */}
        <div className="space-y-3">
          <label className="flex items-center gap-2 text-dark-600 font-medium">
            <MapPin className="h-5 w-5 text-primary-600" />
            Location (Optional)
          </label>
          <input
            type="text"
            value={form.location || ''}
            onChange={e => update('location', e.target.value)}
            className="input-field"
            placeholder="City, District, State"
          />
          <p className="text-xs text-dark-400">Location helps provide more accurate regional recommendations</p>
        </div>

        {/* Error Message */}
        {error && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="bg-red-50 border border-red-200 rounded-xl p-4 text-red-700"
          >
            <div className="flex items-center gap-2">
              <div className="h-5 w-5 rounded-full bg-red-100 flex items-center justify-center">
                <span className="text-red-600 text-xs">!</span>
              </div>
              <span className="font-medium">Error:</span>
              <span>{error}</span>
            </div>
          </motion.div>
        )}

        {/* Action Buttons */}
        <div className="flex flex-col sm:flex-row gap-4 pt-4">
          <motion.button
            type="submit"
            disabled={loading}
            className="btn-primary flex-1 flex items-center justify-center gap-2 disabled:opacity-70 disabled:cursor-not-allowed"
            whileHover={{ scale: loading ? 1 : 1.02 }}
            whileTap={{ scale: loading ? 1 : 0.98 }}
          >
            {loading ? (
              <>
                <Loader2 className="h-5 w-5 animate-spin" />
                Analyzing Your Data...
              </>
            ) : (
              <>
                <Sparkles className="h-5 w-5" />
                Analyze & Get Recommendations
              </>
            )}
          </motion.button>
          
          <motion.button
            type="button"
            onClick={() => setForm(defaultValues)}
            disabled={loading}
            className="btn-secondary flex items-center justify-center gap-2 disabled:opacity-70"
            whileHover={{ scale: loading ? 1 : 1.02 }}
            whileTap={{ scale: loading ? 1 : 0.98 }}
          >
            <RotateCcw className="h-5 w-5" />
            Reset Form
          </motion.button>
        </div>
      </form>
    </motion.div>
  )
}


