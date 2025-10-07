import { useState } from 'react'
import { postAnalyze, postRecommendations } from './api'
import type { AnalyzeRequest, AnalyzeResponse, RecommendationResponse } from './types'
import { BeakerIcon, CloudIcon, MapPinIcon, SunIcon } from '@heroicons/react/24/outline'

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

export function AnalyzeForm({ onAnalysis, onRecommendations }: Props) {
  const [form, setForm] = useState<AnalyzeRequest>(defaultValues)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setLoading(true)
    setError(null)
    try {
      const analysis = await postAnalyze(form)
      onAnalysis(analysis)
      const recs = await postRecommendations(form)
      onRecommendations(recs)
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Request failed')
    } finally {
      setLoading(false)
    }
  }

  function update<K extends keyof AnalyzeRequest>(key: K, value: AnalyzeRequest[K]) {
    setForm(prev => ({ ...prev, [key]: value }))
  }

  const fieldClass = 'mt-1 border border-gray-200 focus:border-emerald-500 focus:ring-emerald-500 rounded-lg p-2 bg-white/80'
  const labelClass = 'flex flex-col text-sm'

  return (
    <div>
      <div className="flex items-center gap-2 mb-3">
        <div className="h-8 w-8 rounded-lg bg-emerald-100 text-emerald-700 flex items-center justify-center">🧪</div>
        <h2 className="text-lg font-semibold">Input Soil and Environmental Data</h2>
      </div>
      <p className="text-xs text-gray-600 mb-4">Provide your field conditions to get accurate recommendations.</p>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="grid grid-cols-2 gap-4">
          <label className={labelClass}>
            <span className="flex items-center gap-2"><BeakerIcon className="h-4 w-4" />Soil Type</span>
            <select className={fieldClass} value={form.soil_type} onChange={e => update('soil_type', e.target.value)}>
              <option>Loamy</option>
              <option>Clay</option>
              <option>Sandy</option>
              <option>Sandy Loam</option>
              <option>Clay Loam</option>
              <option>Silty Loam</option>
            </select>
          </label>
          <label className={labelClass}>
            <span className="flex items-center gap-2"><BeakerIcon className="h-4 w-4" />Soil pH</span>
            <input className={fieldClass} type="number" step="0.1" value={form.soil_ph} onChange={e => update('soil_ph', Number(e.target.value))} />
          </label>
          <label className={labelClass}>
            <span className="flex items-center gap-2"><SunIcon className="h-4 w-4" />Temperature (°C)</span>
            <input className={fieldClass} type="number" value={form.temperature_c} onChange={e => update('temperature_c', Number(e.target.value))} />
          </label>
          <label className={labelClass}>
            <span className="flex items-center gap-2"><CloudIcon className="h-4 w-4" />Humidity (%)</span>
            <input className={fieldClass} type="number" value={form.humidity_percent} onChange={e => update('humidity_percent', Number(e.target.value))} />
          </label>
          <label className={labelClass}>
            <span className="flex items-center gap-2"><CloudIcon className="h-4 w-4" />Rainfall (mm/month)</span>
            <input className={fieldClass} type="number" value={form.rainfall_mm_per_month} onChange={e => update('rainfall_mm_per_month', Number(e.target.value))} />
          </label>
          <label className={labelClass}>
            <span className="flex items-center gap-2"><CloudIcon className="h-4 w-4" />Season</span>
            <select className={fieldClass} value={form.season} onChange={e => update('season', e.target.value)}>
              <option>Kharif</option>
              <option>Rabi</option>
              <option>Zaid</option>
            </select>
          </label>
          <label className="col-span-2 flex flex-col text-sm">
            <span className="flex items-center gap-2"><MapPinIcon className="h-4 w-4" />Location (optional)</span>
            <input className={fieldClass} type="text" value={form.location || ''} onChange={e => update('location', e.target.value)} placeholder="City, District" />
          </label>
        </div>

        {error && <div className="text-red-600 text-sm">{error}</div>}

        <div className="flex gap-3">
          <button type="submit" className="bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg px-4 py-2 shadow disabled:opacity-70" disabled={loading}>
            {loading ? 'Analyzing…' : 'Analyze & Recommend'}
          </button>
          <button type="button" className="text-sm text-gray-600 hover:text-gray-800" onClick={() => setForm(defaultValues)} disabled={loading}>Reset</button>
        </div>
      </form>
    </div>
  )
}


