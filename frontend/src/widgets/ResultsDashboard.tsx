import type { AnalyzeResponse, RecommendationResponse } from './types'
import { ResponsiveContainer, RadialBarChart, RadialBar } from 'recharts'

type Props = {
  analysis: AnalyzeResponse | null
  recs: RecommendationResponse | null
}

export function ResultsDashboard({ analysis, recs }: Props) {
  const yieldValue = recs?.yield_prediction?.expected_yield_index ?? 0
  const chartData = [{ name: 'Yield', value: yieldValue, fill: '#10b981' }]

  return (
    <div className="space-y-5">
      <div>
        <div className="flex items-center gap-2 mb-2">
          <div className="h-8 w-8 rounded-lg bg-emerald-100 text-emerald-700 flex items-center justify-center">🔍</div>
          <h2 className="text-lg font-semibold">Soil & Climate Analysis</h2>
        </div>
        {!analysis ? (
          <div className="text-gray-500 text-sm">No analysis yet. Submit the form to see results.</div>
        ) : (
          <div className="grid grid-cols-2 gap-3 text-sm">
            <Info label="pH" value={analysis.analysis.ph_category} />
            <Info label="Moisture" value={analysis.analysis.moisture_level} />
            <Info label="Temperature" value={analysis.analysis.temp_category} />
            <Info label="Humidity" value={analysis.analysis.humidity_category} />
          </div>
        )}
      </div>

      <div>
        <div className="flex items-center gap-2 mb-2">
          <div className="h-8 w-8 rounded-lg bg-emerald-100 text-emerald-700 flex items-center justify-center">🌱</div>
          <h2 className="text-lg font-semibold">Recommendations</h2>
        </div>
        {!recs ? (
          <div className="text-gray-500 text-sm">No recommendations yet.</div>
        ) : (
          <div className="space-y-4 text-sm">
            <div>
              <div className="font-medium mb-1">Recommended Crops</div>
              <div className="flex flex-wrap gap-2">
                {recs.recommended_crops.map((c, i) => (
                  <span key={i} className="inline-flex items-center gap-1 bg-emerald-50 text-emerald-700 border border-emerald-200 px-2 py-1 rounded-full">
                    {c.crop}
                  </span>
                ))}
              </div>
              <ul className="list-disc list-inside space-y-1 mt-2 text-gray-700">
                {recs.recommended_crops.map((c, i) => (
                  <li key={i}><span className="font-medium">{c.crop}:</span> {c.reason}</li>
                ))}
              </ul>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <Info label="Fertilizer (N:P:K)" value={recs.fertilizer.npk_ratio} />
              <Info label="Irrigation" value={`${recs.irrigation.method} – ${recs.irrigation.notes}`} />
            </div>
            <div>
              <div className="font-medium mb-1">Pest & Disease Prevention</div>
              <ul className="list-disc list-inside space-y-1 text-gray-700">
                {recs.pest_tips.map((p, i) => (
                  <li key={i}>{p.tip}</li>
                ))}
              </ul>
            </div>
          </div>
        )}
      </div>

      <div>
        <div className="flex items-center gap-2 mb-2">
          <div className="h-8 w-8 rounded-lg bg-emerald-100 text-emerald-700 flex items-center justify-center">📈</div>
          <h2 className="text-lg font-semibold">Predicted Yield Index</h2>
        </div>
        <div className="bg-gradient-to-br from-emerald-50 to-white border border-emerald-100 rounded-xl p-3">
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <RadialBarChart innerRadius="70%" outerRadius="100%" data={chartData} startAngle={90} endAngle={-270}>
                <RadialBar dataKey="value" cornerRadius={12} background fill="#e5e7eb" />
              </RadialBarChart>
            </ResponsiveContainer>
          </div>
          <div className="text-center text-2xl font-bold text-emerald-700">{yieldValue}%</div>
          {recs && (
            <ul className="mt-2 list-disc list-inside text-sm text-gray-700">
              {recs.yield_prediction.tips.map((t, i) => (
                <li key={i}>{t}</li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  )
}

function Info({ label, value }: { label: string; value: string }) {
  return (
    <div className="border rounded-lg p-2 bg-white/80">
      <div className="text-gray-500 text-xs">{label}</div>
      <div className="font-medium">{value}</div>
    </div>
  )
}


