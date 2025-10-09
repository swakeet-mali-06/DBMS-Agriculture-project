import { motion } from 'framer-motion'
import type { AnalyzeResponse, RecommendationResponse } from './types'
import { ResponsiveContainer, RadialBarChart, RadialBar, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, PieChart, Pie, Cell } from 'recharts'
import { 
  TrendingUp, 
  Droplets, 
  Thermometer, 
  CloudRain, 
  Leaf, 
  Shield, 
  Zap,
  BarChart3,
  Target,
  CheckCircle,
  AlertTriangle,
  Info
} from 'lucide-react'

type Props = {
  analysis: AnalyzeResponse | null
  recs: RecommendationResponse | null
}

export function ResultsDashboard({ analysis, recs }: Props) {
  const yieldValue = recs?.yield_prediction?.expected_yield_index ?? 0
  
  // Chart data
  const yieldChartData = [
    { name: 'Current', value: yieldValue, fill: '#4CAF50' },
    { name: 'Potential', value: 100 - yieldValue, fill: '#E5E7EB' }
  ]

  const soilHealthData = analysis ? [
    { name: 'pH Level', value: getPHScore(analysis.analysis.ph_category), color: '#4CAF50' },
    { name: 'Moisture', value: getMoistureScore(analysis.analysis.moisture_level), color: '#2196F3' },
    { name: 'Temperature', value: getTempScore(analysis.analysis.temp_category), color: '#FF9800' },
    { name: 'Humidity', value: getHumidityScore(analysis.analysis.humidity_category), color: '#9C27B0' }
  ] : []

  const cropComparisonData = recs ? recs.recommended_crops.map((crop, index) => ({
    name: crop.crop,
    suitability: 85 + (index * 5), // Mock suitability score
    fill: `hsl(${120 + index * 30}, 70%, 50%)`
  })) : []

  if (!analysis && !recs) {
    return (
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex flex-col items-center justify-center py-12 text-center"
      >
        <div className="h-20 w-20 rounded-full bg-primary-100 flex items-center justify-center mb-4">
          <BarChart3 className="h-10 w-10 text-primary-600" />
        </div>
        <h3 className="text-xl font-poppins font-semibold text-dark-500 mb-2">Ready for Analysis</h3>
        <p className="text-dark-400 max-w-sm">
          Submit your soil and environmental data to get comprehensive insights and recommendations.
        </p>
      </motion.div>
    )
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="space-y-8"
    >
      {/* Top Summary Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {analysis && (
          <>
            <SummaryCard
              icon={<Droplets className="h-6 w-6" />}
              label="Soil pH"
              value={analysis.analysis.ph_category}
              color="primary"
            />
            <SummaryCard
              icon={<Thermometer className="h-6 w-6" />}
              label="Temperature"
              value={analysis.analysis.temp_category}
              color="earth"
            />
            <SummaryCard
              icon={<CloudRain className="h-6 w-6" />}
              label="Humidity"
              value={analysis.analysis.humidity_category}
              color="accent"
            />
            <SummaryCard
              icon={<Leaf className="h-6 w-6" />}
              label="Moisture"
              value={analysis.analysis.moisture_level}
              color="primary"
            />
          </>
        )}
      </div>

      {/* Crop Recommendations */}
      {recs && (
        <div className="card p-6">
          <div className="flex items-center gap-3 mb-6">
            <div className="h-12 w-12 rounded-xl bg-primary-100 flex items-center justify-center">
              <Leaf className="h-6 w-6 text-primary-600" />
            </div>
            <div>
              <h3 className="text-xl font-poppins font-bold text-dark-500">Recommended Crops</h3>
              <p className="text-dark-400">AI-selected crops based on your soil conditions</p>
            </div>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
            {recs.recommended_crops.map((crop, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className="bg-gradient-to-br from-primary-50 to-primary-100 rounded-xl p-4 border border-primary-200 hover:shadow-soft transition-all duration-300"
              >
                <div className="flex items-center gap-3 mb-3">
                  <div className="h-10 w-10 rounded-lg bg-primary-200 flex items-center justify-center">
                    <span className="text-lg">🌾</span>
                  </div>
                  <div>
                    <h4 className="font-poppins font-semibold text-dark-600">{crop.crop}</h4>
                    <div className="flex items-center gap-1">
                      <div className="h-2 w-16 bg-primary-200 rounded-full overflow-hidden">
                        <div 
                          className="h-full bg-primary-500 rounded-full transition-all duration-1000"
                          style={{ width: `${85 + index * 5}%` }}
                        />
                      </div>
                      <span className="text-xs text-primary-600 font-medium">{85 + index * 5}%</span>
                    </div>
                  </div>
                </div>
                <p className="text-sm text-dark-500">{crop.reason}</p>
              </motion.div>
            ))}
          </div>

          {/* Crop Suitability Chart */}
          <div className="bg-white rounded-xl p-4 border border-gray-100">
            <h4 className="font-medium text-dark-600 mb-4">Crop Suitability Comparison</h4>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={cropComparisonData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                  <XAxis dataKey="name" stroke="#6B7280" />
                  <YAxis stroke="#6B7280" />
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: 'white', 
                      border: '1px solid #E5E7EB', 
                      borderRadius: '12px',
                      boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'
                    }}
                  />
                  <Bar dataKey="suitability" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      )}

      {/* Soil Health Analysis */}
      {analysis && (
        <div className="card p-6">
          <div className="flex items-center gap-3 mb-6">
            <div className="h-12 w-12 rounded-xl bg-earth-100 flex items-center justify-center">
              <Target className="h-6 w-6 text-earth-600" />
            </div>
            <div>
              <h3 className="text-xl font-poppins font-bold text-dark-500">Soil Health Analysis</h3>
              <p className="text-dark-400">Comprehensive assessment of your soil conditions</p>
            </div>
          </div>

          <div className="grid md:grid-cols-2 gap-6">
            <div className="space-y-4">
              {soilHealthData.map((item, index) => (
                <motion.div
                  key={item.name}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                  className="flex items-center justify-between p-4 bg-white rounded-xl border border-gray-100"
                >
                  <div className="flex items-center gap-3">
                    <div 
                      className="h-4 w-4 rounded-full"
                      style={{ backgroundColor: item.color }}
                    />
                    <span className="font-medium text-dark-600">{item.name}</span>
                  </div>
                  <div className="flex items-center gap-3">
                    <div className="h-2 w-20 bg-gray-200 rounded-full overflow-hidden">
                      <div 
                        className="h-full transition-all duration-1000"
                        style={{ 
                          width: `${item.value}%`,
                          backgroundColor: item.color
                        }}
                      />
                    </div>
                    <span className="text-sm font-medium text-dark-500 w-8">{item.value}%</span>
                  </div>
                </motion.div>
              ))}
            </div>

            <div className="bg-gradient-to-br from-primary-50 to-primary-100 rounded-xl p-6">
              <h4 className="font-semibold text-dark-600 mb-4">Overall Soil Health</h4>
              <div className="h-48">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={soilHealthData}
                      cx="50%"
                      cy="50%"
                      innerRadius={40}
                      outerRadius={80}
                      paddingAngle={5}
                      dataKey="value"
                    >
                      {soilHealthData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-primary-600">
                  {Math.round(soilHealthData.reduce((acc, item) => acc + item.value, 0) / soilHealthData.length)}%
                </div>
                <div className="text-sm text-dark-500">Health Score</div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Farming Recommendations */}
      {recs && (
        <div className="grid md:grid-cols-2 gap-6">
          {/* Fertilizer & Irrigation */}
          <div className="card p-6">
            <div className="flex items-center gap-3 mb-6">
              <div className="h-12 w-12 rounded-xl bg-accent-100 flex items-center justify-center">
                <Zap className="h-6 w-6 text-accent-600" />
              </div>
              <div>
                <h3 className="text-xl font-poppins font-bold text-dark-500">Farming Recommendations</h3>
                <p className="text-dark-400">Optimize your farming practices</p>
              </div>
            </div>

            <div className="space-y-4">
              <div className="bg-gradient-to-r from-primary-50 to-primary-100 rounded-xl p-4 border border-primary-200">
                <div className="flex items-center gap-2 mb-2">
                  <div className="h-6 w-6 rounded-full bg-primary-500 flex items-center justify-center">
                    <span className="text-white text-xs">N</span>
                  </div>
                  <span className="font-medium text-dark-600">Fertilizer Recommendation</span>
                </div>
                <p className="text-dark-600 font-semibold">{recs.fertilizer.npk_ratio}</p>
                <p className="text-sm text-dark-500 mt-1">Balanced nutrient composition for optimal growth</p>
              </div>

              <div className="bg-gradient-to-r from-earth-50 to-earth-100 rounded-xl p-4 border border-earth-200">
                <div className="flex items-center gap-2 mb-2">
                  <Droplets className="h-5 w-5 text-earth-600" />
                  <span className="font-medium text-dark-600">Irrigation Method</span>
                </div>
                <p className="text-dark-600 font-semibold">{recs.irrigation.method}</p>
                <p className="text-sm text-dark-500 mt-1">{recs.irrigation.notes}</p>
              </div>
            </div>
          </div>

          {/* Pest Prevention */}
          <div className="card p-6">
            <div className="flex items-center gap-3 mb-6">
              <div className="h-12 w-12 rounded-xl bg-red-100 flex items-center justify-center">
                <Shield className="h-6 w-6 text-red-600" />
              </div>
              <div>
                <h3 className="text-xl font-poppins font-bold text-dark-500">Pest & Disease Prevention</h3>
                <p className="text-dark-400">Protect your crops proactively</p>
              </div>
            </div>

            <div className="space-y-3">
              {recs.pest_tips.map((tip, index) => (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, x: 20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                  className="flex items-start gap-3 p-3 bg-white rounded-lg border border-gray-100 hover:shadow-soft transition-all duration-200"
                >
                  <div className="h-6 w-6 rounded-full bg-primary-100 flex items-center justify-center flex-shrink-0 mt-0.5">
                    <CheckCircle className="h-4 w-4 text-primary-600" />
                  </div>
                  <p className="text-sm text-dark-600">{tip.tip}</p>
                </motion.div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Yield Prediction */}
      {recs && (
        <div className="card p-6">
          <div className="flex items-center gap-3 mb-6">
            <div className="h-12 w-12 rounded-xl bg-accent-100 flex items-center justify-center">
              <TrendingUp className="h-6 w-6 text-accent-600" />
            </div>
            <div>
              <h3 className="text-xl font-poppins font-bold text-dark-500">Yield Prediction</h3>
              <p className="text-dark-400">Expected crop yield based on current conditions</p>
            </div>
          </div>

          <div className="grid md:grid-cols-2 gap-6">
            <div className="bg-gradient-to-br from-accent-50 to-accent-100 rounded-xl p-6">
              <div className="h-48 mb-4">
                <ResponsiveContainer width="100%" height="100%">
                  <RadialBarChart innerRadius="60%" outerRadius="90%" data={yieldChartData} startAngle={90} endAngle={-270}>
                    <RadialBar dataKey="value" cornerRadius={12} background fill="#E5E7EB" />
                  </RadialBarChart>
                </ResponsiveContainer>
              </div>
              <div className="text-center">
                <div className="text-4xl font-bold text-accent-600 mb-2">{yieldValue}%</div>
                <div className="text-dark-600 font-medium">Expected Yield Index</div>
                <div className="text-sm text-dark-500 mt-1">Based on soil and climate analysis</div>
              </div>
            </div>

            <div className="space-y-4">
              <h4 className="font-semibold text-dark-600 mb-4">Yield Optimization Tips</h4>
              {recs.yield_prediction.tips.map((tip, index) => (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.1 }}
                  className="flex items-start gap-3 p-3 bg-white rounded-lg border border-gray-100"
                >
                  <div className="h-6 w-6 rounded-full bg-accent-100 flex items-center justify-center flex-shrink-0 mt-0.5">
                    <Info className="h-4 w-4 text-accent-600" />
                  </div>
                  <p className="text-sm text-dark-600">{tip}</p>
                </motion.div>
              ))}
            </div>
          </div>
        </div>
      )}
    </motion.div>
  )
}

function SummaryCard({ icon, label, value, color }: { 
  icon: React.ReactNode
  label: string
  value: string
  color: 'primary' | 'earth' | 'accent'
}) {
  const colorClasses = {
    primary: 'bg-primary-50 border-primary-200 text-primary-600',
    earth: 'bg-earth-50 border-earth-200 text-earth-600',
    accent: 'bg-accent-50 border-accent-200 text-accent-600'
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className={`card p-4 ${colorClasses[color]} border-2`}
    >
      <div className="flex items-center gap-3">
        <div className="h-8 w-8 rounded-lg bg-white/80 flex items-center justify-center">
          {icon}
        </div>
        <div>
          <div className="text-xs font-medium opacity-80">{label}</div>
          <div className="text-sm font-bold">{value}</div>
        </div>
      </div>
    </motion.div>
  )
}

// Helper functions for scoring
function getPHScore(phCategory: string): number {
  switch (phCategory.toLowerCase()) {
    case 'optimal': return 95
    case 'good': return 80
    case 'fair': return 65
    case 'poor': return 45
    default: return 50
  }
}

function getMoistureScore(moistureLevel: string): number {
  switch (moistureLevel.toLowerCase()) {
    case 'optimal': return 90
    case 'adequate': return 75
    case 'low': return 55
    case 'very low': return 30
    default: return 60
  }
}

function getTempScore(tempCategory: string): number {
  switch (tempCategory.toLowerCase()) {
    case 'optimal': return 95
    case 'good': return 80
    case 'fair': return 65
    case 'poor': return 45
    default: return 50
  }
}

function getHumidityScore(humidityCategory: string): number {
  switch (humidityCategory.toLowerCase()) {
    case 'optimal': return 90
    case 'good': return 75
    case 'fair': return 60
    case 'poor': return 40
    default: return 55
  }
}


