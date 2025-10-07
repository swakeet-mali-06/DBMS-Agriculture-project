import { useState } from 'react'
import { AnalyzeForm } from '../widgets/AnalyzeForm'
import { ResultsDashboard } from '../widgets/ResultsDashboard'
import type { AnalyzeResponse, RecommendationResponse } from '../widgets/types'

function Card({ children, className = '' }: { children: React.ReactNode; className?: string }) {
  return (
    <div className={`bg-white/70 backdrop-blur rounded-2xl shadow border border-gray-200 ${className}`}>
      {children}
    </div>
  )
}

export default function App() {
  const [analysis, setAnalysis] = useState<AnalyzeResponse | null>(null)
  const [recs, setRecs] = useState<RecommendationResponse | null>(null)

  return (
    <div className="min-h-screen bg-gradient-to-b from-green-50 via-emerald-50 to-white">
      <header className="sticky top-0 z-30 bg-gradient-to-r from-green-700 to-emerald-600 text-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="h-8 w-8 rounded-lg bg-white/20 flex items-center justify-center font-bold">🌾</div>
            <h1 className="text-lg md:text-xl font-semibold tracking-tight">Smart Agriculture Advisor</h1>
          </div>
          <a href="https://fastapi.tiangolo.com/" target="_blank" className="text-white/90 hover:text-white text-sm">API Docs</a>
        </div>
      </header>

      <section className="max-w-7xl mx-auto px-4 py-8">
        <div className="mb-6">
          <h2 className="text-2xl font-semibold text-gray-900">Plan your next crop with confidence</h2>
          <p className="text-gray-600 mt-1">Enter soil and weather parameters to get tailored crop recommendations and yield tips.</p>
        </div>
        <div className="grid lg:grid-cols-2 gap-6 items-start">
          <Card className="p-4">
            <AnalyzeForm onAnalysis={setAnalysis} onRecommendations={setRecs} />
          </Card>
          <Card className="p-4">
            <ResultsDashboard analysis={analysis} recs={recs} />
          </Card>
        </div>
      </section>

      <footer className="border-t bg-white/60 backdrop-blur">
        <div className="max-w-7xl mx-auto px-4 py-6 text-center text-sm text-gray-600">
          © {new Date().getFullYear()} Smart Agri • Built with React + Tailwind
        </div>
      </footer>
    </div>
  )
}


