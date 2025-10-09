import { useState } from 'react'
import { motion } from 'framer-motion'
import { AnalyzeForm } from '../widgets/AnalyzeForm'
import { ResultsDashboard } from '../widgets/ResultsDashboard'
import type { AnalyzeResponse, RecommendationResponse } from '../widgets/types'
import { 
  Leaf, 
  Droplets, 
  Thermometer, 
  CloudRain, 
  BarChart3, 
  MapPin, 
  Phone, 
  Mail, 
  Facebook, 
  MessageCircle,
  Menu,
  X
} from 'lucide-react'

function Card({ children, className = '' }: { children: React.ReactNode; className?: string }) {
  return (
    <div className={`card ${className}`}>
      {children}
    </div>
  )
}

export default function App() {
  const [analysis, setAnalysis] = useState<AnalyzeResponse | null>(null)
  const [recs, setRecs] = useState<RecommendationResponse | null>(null)
  const [showMobileMenu, setShowMobileMenu] = useState(false)
  const [currentPage, setCurrentPage] = useState<'home' | 'analyze'>('home')

  const scrollToAnalyze = () => {
    setCurrentPage('analyze')
    document.getElementById('analyze-section')?.scrollIntoView({ behavior: 'smooth' })
  }

  return (
    <div className="min-h-screen bg-background-primary font-inter">
      {/* Navigation */}
      <header className="sticky top-0 z-50 bg-white/95 backdrop-blur-md shadow-soft border-b border-white/20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            {/* Logo */}
            <motion.div 
              className="flex items-center gap-3"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.5 }}
            >
              <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-primary-500 to-primary-600 flex items-center justify-center shadow-glow">
                <Leaf className="h-6 w-6 text-white" />
              </div>
              <h1 className="text-xl font-poppins font-bold gradient-text">AgriSmart</h1>
            </motion.div>

            {/* Desktop Navigation */}
            <nav className="hidden md:flex items-center space-x-8">
              <a href="#" className="text-dark-500 hover:text-primary-600 font-medium transition-colors">Home</a>
              <button onClick={() => setCurrentPage('analyze')} className="text-dark-500 hover:text-primary-600 font-medium transition-colors">Analyze Soil</button>
              <a href="#" className="text-dark-500 hover:text-primary-600 font-medium transition-colors">Weather</a>
              <a href="#" className="text-dark-500 hover:text-primary-600 font-medium transition-colors">About</a>
              <a href="#" className="text-dark-500 hover:text-primary-600 font-medium transition-colors">Contact</a>
            </nav>

            {/* CTA Button */}
            <motion.button
              onClick={scrollToAnalyze}
              className="hidden md:flex btn-primary"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              Start Analysis
            </motion.button>

            {/* Mobile Menu Button */}
            <button
              onClick={() => setShowMobileMenu(!showMobileMenu)}
              className="md:hidden p-2 rounded-lg hover:bg-gray-100 transition-colors"
            >
              {showMobileMenu ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
            </button>
          </div>

          {/* Mobile Menu */}
          {showMobileMenu && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              className="md:hidden py-4 border-t border-gray-200"
            >
              <nav className="flex flex-col space-y-4">
                <a href="#" className="text-dark-500 hover:text-primary-600 font-medium">Home</a>
                <button onClick={() => {setCurrentPage('analyze'); setShowMobileMenu(false)}} className="text-dark-500 hover:text-primary-600 font-medium text-left">Analyze Soil</button>
                <a href="#" className="text-dark-500 hover:text-primary-600 font-medium">Weather</a>
                <a href="#" className="text-dark-500 hover:text-primary-600 font-medium">About</a>
                <a href="#" className="text-dark-500 hover:text-primary-600 font-medium">Contact</a>
                <button onClick={scrollToAnalyze} className="btn-primary w-full mt-4">Start Analysis</button>
              </nav>
            </motion.div>
          )}
        </div>
      </header>

      {currentPage === 'home' ? (
        <>
          {/* Hero Section */}
          <section className="relative overflow-hidden">
            {/* Background with gradient overlay */}
            <div className="absolute inset-0 bg-gradient-to-r from-primary-700/70 via-primary-600/50 to-transparent"></div>
            <div className="absolute inset-0 opacity-5">
              <div className="absolute inset-0" style={{
                backgroundImage: `url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.1'%3E%3Ccircle cx='30' cy='30' r='2'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E")`
              }}></div>
            </div>
            
            <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 lg:py-32">
              <div className="lg:grid lg:grid-cols-2 lg:gap-12 items-center">
                <motion.div
                  initial={{ opacity: 0, y: 30 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.8 }}
                >
                  <h1 className="text-4xl sm:text-5xl lg:text-6xl font-poppins font-bold text-white mb-6 leading-tight">
                    Empowering Farmers with{' '}
                    <span className="text-accent-400">Smart Crop</span>{' '}
                    Insights 🌾
                  </h1>
                  <p className="text-xl text-white/90 mb-8 leading-relaxed">
                    Get crop recommendations, soil health insights, and yield improvement tips — all in one place.
                  </p>
                  <div className="flex flex-col sm:flex-row gap-4">
                    <motion.button
                      onClick={scrollToAnalyze}
                      className="btn-primary text-lg px-8 py-4"
                      whileHover={{ scale: 1.05 }}
                      whileTap={{ scale: 0.95 }}
                    >
                      Analyze My Soil
                    </motion.button>
                    <motion.button
                      className="btn-secondary text-lg px-8 py-4"
                      whileHover={{ scale: 1.05 }}
                      whileTap={{ scale: 0.95 }}
                    >
                      View Demo
                    </motion.button>
                  </div>
                </motion.div>
                
                <motion.div
                  initial={{ opacity: 0, x: 30 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.8, delay: 0.2 }}
                  className="mt-12 lg:mt-0"
                >
                  <div className="relative">
                    <div className="absolute inset-0 bg-gradient-to-r from-primary-400 to-primary-600 rounded-3xl transform rotate-3"></div>
                    <div className="relative bg-white/10 backdrop-blur-sm rounded-3xl p-8 border border-white/20">
                      <div className="text-center">
                        <div className="h-24 w-24 bg-accent-400/20 rounded-full flex items-center justify-center mx-auto mb-4 animate-bounce-gentle">
                          <BarChart3 className="h-12 w-12 text-accent-400" />
                        </div>
                        <h3 className="text-white text-xl font-semibold mb-2">Smart Analytics</h3>
                        <p className="text-white/80">AI-powered insights for better farming decisions</p>
                      </div>
                    </div>
                  </div>
                </motion.div>
              </div>
            </div>
          </section>

          {/* Features Section */}
          <section className="py-20 bg-white/50">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
              <motion.div
                initial={{ opacity: 0, y: 30 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.8 }}
                viewport={{ once: true }}
                className="text-center mb-16"
              >
                <h2 className="text-3xl sm:text-4xl font-poppins font-bold text-dark-500 mb-4">
                  Everything You Need for{' '}
                  <span className="gradient-text">Smart Farming</span>
                </h2>
                <p className="text-xl text-dark-400 max-w-3xl mx-auto">
                  Our comprehensive platform provides all the tools and insights you need to optimize your farming operations.
                </p>
              </motion.div>

              <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
                {[
                  {
                    icon: <Droplets className="h-8 w-8 text-primary-600" />,
                    title: "Soil Analysis",
                    description: "Comprehensive soil health assessment with detailed nutrient analysis and recommendations."
                  },
                  {
                    icon: <Thermometer className="h-8 w-8 text-primary-600" />,
                    title: "Weather Insights",
                    description: "Real-time weather data and forecasts to help you plan your farming activities."
                  },
                  {
                    icon: <Leaf className="h-8 w-8 text-primary-600" />,
                    title: "Crop Recommendation",
                    description: "AI-powered crop suggestions based on your soil type, climate, and farming goals."
                  },
                  {
                    icon: <BarChart3 className="h-8 w-8 text-primary-600" />,
                    title: "Yield Optimization",
                    description: "Data-driven strategies to maximize your crop yield and farming profitability."
                  }
                ].map((feature, index) => (
                  <motion.div
                    key={index}
                    initial={{ opacity: 0, y: 30 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.5, delay: index * 0.1 }}
                    viewport={{ once: true }}
                    className="card card-hover p-6 text-center group"
                  >
                    <div className="h-16 w-16 bg-primary-50 rounded-2xl flex items-center justify-center mx-auto mb-4 group-hover:bg-primary-100 transition-colors">
                      {feature.icon}
                    </div>
                    <h3 className="text-xl font-poppins font-semibold text-dark-500 mb-3">{feature.title}</h3>
                    <p className="text-dark-400 leading-relaxed">{feature.description}</p>
                  </motion.div>
                ))}
              </div>
            </div>
          </section>

          {/* CTA Section */}
          <section className="py-20 bg-gradient-to-r from-primary-600 to-primary-700">
            <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
              <motion.div
                initial={{ opacity: 0, y: 30 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.8 }}
                viewport={{ once: true }}
              >
                <h2 className="text-3xl sm:text-4xl font-poppins font-bold text-white mb-6">
                  Ready to Transform Your Farming?
                </h2>
                <p className="text-xl text-white/90 mb-8">
                  Join thousands of farmers who are already using AgriSmart to optimize their crop yields.
                </p>
                <motion.button
                  onClick={scrollToAnalyze}
                  className="bg-accent-400 hover:bg-accent-500 text-dark-700 px-8 py-4 rounded-xl font-semibold text-lg shadow-soft hover:shadow-glow-yellow transition-all duration-200"
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                >
                  Get Started Now
                </motion.button>
              </motion.div>
        </div>
          </section>
        </>
      ) : (
        /* Analysis Section */
        <section id="analyze-section" className="py-12">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <motion.div
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5 }}
              className="mb-8 text-center"
            >
              <h2 className="text-3xl sm:text-4xl font-poppins font-bold text-dark-500 mb-4">
                Plan Your Next Crop with{' '}
                <span className="gradient-text">Confidence</span>
              </h2>
              <p className="text-xl text-dark-400 max-w-3xl mx-auto">
                Enter soil and weather parameters to get tailored crop recommendations and yield tips.
              </p>
            </motion.div>
            
            <div className="grid lg:grid-cols-2 gap-8 items-start">
              <Card className="p-6">
            <AnalyzeForm onAnalysis={setAnalysis} onRecommendations={setRecs} />
          </Card>
              <Card className="p-6">
            <ResultsDashboard analysis={analysis} recs={recs} />
          </Card>
            </div>
        </div>
      </section>
      )}

      {/* Footer */}
      <footer className="bg-dark-500 text-white py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-4 gap-8">
            <div className="md:col-span-2">
              <div className="flex items-center gap-3 mb-4">
                <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-primary-500 to-primary-600 flex items-center justify-center">
                  <Leaf className="h-6 w-6 text-white" />
                </div>
                <h3 className="text-2xl font-poppins font-bold">AgriSmart</h3>
              </div>
              <p className="text-white/80 mb-6 max-w-md">
                Empowering farmers with smart crop insights and data-driven recommendations for sustainable agriculture.
              </p>
              <div className="flex space-x-4">
                <a href="#" className="h-10 w-10 bg-white/10 rounded-lg flex items-center justify-center hover:bg-white/20 transition-colors">
                  <Facebook className="h-5 w-5" />
                </a>
                <a href="#" className="h-10 w-10 bg-white/10 rounded-lg flex items-center justify-center hover:bg-white/20 transition-colors">
                  <MessageCircle className="h-5 w-5" />
                </a>
                <a href="#" className="h-10 w-10 bg-white/10 rounded-lg flex items-center justify-center hover:bg-white/20 transition-colors">
                  <Mail className="h-5 w-5" />
                </a>
              </div>
            </div>
            
            <div>
              <h4 className="font-poppins font-semibold mb-4">Quick Links</h4>
              <ul className="space-y-2">
                <li><a href="#" className="text-white/80 hover:text-white transition-colors">About</a></li>
                <li><a href="#" className="text-white/80 hover:text-white transition-colors">Contact</a></li>
                <li><a href="#" className="text-white/80 hover:text-white transition-colors">Privacy Policy</a></li>
                <li><a href="#" className="text-white/80 hover:text-white transition-colors">Terms of Service</a></li>
              </ul>
            </div>
            
            <div>
              <h4 className="font-poppins font-semibold mb-4">Contact Info</h4>
              <div className="space-y-2">
                <div className="flex items-center gap-2 text-white/80">
                  <Phone className="h-4 w-4" />
                  <span>+1 (555) 123-4567</span>
                </div>
                <div className="flex items-center gap-2 text-white/80">
                  <Mail className="h-4 w-4" />
                  <span>hello@agrismart.com</span>
                </div>
                <div className="flex items-center gap-2 text-white/80">
                  <MapPin className="h-4 w-4" />
                  <span>Farm Valley, CA</span>
                </div>
              </div>
            </div>
          </div>
          
          <div className="border-t border-white/20 mt-8 pt-8 text-center">
            <p className="text-white/80">
              © {new Date().getFullYear()} AgriSmart. Empowering Sustainable Farming.
            </p>
          </div>
        </div>
      </footer>
    </div>
  )
}


