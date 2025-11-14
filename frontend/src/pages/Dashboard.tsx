import { useEffect } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { StatusBanner } from '@/components/dashboard/StatusBanner'
import { 
  TotalProvidersCard, 
  ValidatedProvidersCard, 
  FlaggedProvidersCard, 
  AverageConfidenceCard 
} from '@/components/dashboard/MetricsCard'
import { 
  ValidationStatusChart, 
  ThroughputChart, 
  ConfidenceDistributionChart, 
  AgentPerformanceChart 
} from '@/components/dashboard/Charts'
import { useValidationStore } from '@/store/validationStore'
import { useWebSocket } from '@/hooks/useWebSocket'
import { 
  Upload, 
  Monitor, 
  FileText
} from 'lucide-react'

export const Dashboard = () => {
  const { 
    metrics, 
    setProviders,
    updateMetrics 
  } = useValidationStore()
  const { requestMetrics } = useWebSocket()

  // const summary = getValidationSummary()

  useEffect(() => {
    // Request initial metrics
    requestMetrics()

    // Mock some initial data for demonstration
    const mockProviders = [
      {
        id: '1',
        name: 'Dr. John Smith',
        npi: '1234567890',
        specialty: 'Cardiology',
        city: 'New York',
        state: 'NY',
        confidence: 0.95,
        status: 'valid' as const,
        lastUpdated: new Date().toISOString(),
        validationResults: []
      },
      {
        id: '2',
        name: 'Dr. Jane Doe',
        npi: '0987654321',
        specialty: 'Dermatology',
        city: 'Los Angeles',
        state: 'CA',
        confidence: 0.78,
        status: 'flagged' as const,
        lastUpdated: new Date().toISOString(),
        validationResults: []
      },
      {
        id: '3',
        name: 'Dr. Mike Johnson',
        npi: '1122334455',
        specialty: 'Neurology',
        city: 'Chicago',
        state: 'IL',
        confidence: 0.88,
        status: 'valid' as const,
        lastUpdated: new Date().toISOString(),
        validationResults: []
      }
    ]

    setProviders(mockProviders)
    updateMetrics({
      totalProviders: mockProviders.length,
      validatedProviders: mockProviders.filter(p => p.status === 'valid').length,
      flaggedProviders: mockProviders.filter(p => p.status === 'flagged').length,
      averageConfidence: mockProviders.reduce((acc, p) => acc + p.confidence, 0) / mockProviders.length,
      processingSpeed: 12.5,
      accuracy: 0.92,
      uptime: 99.8
    })
  }, [setProviders, updateMetrics, requestMetrics])

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600 mt-1">
            Healthcare Provider Data Validation - AI Control Center
          </p>
        </div>
        <div className="flex items-center space-x-3">
          <Link to="/upload">
            <Button className="bg-medical-500 hover:bg-medical-600 text-white">
              <Upload className="w-4 h-4 mr-2" />
              Upload Data
            </Button>
          </Link>
          <Link to="/console">
            <Button variant="outline">
              <Monitor className="w-4 h-4 mr-2" />
              Live Console
            </Button>
          </Link>
        </div>
      </div>

      {/* Status Banner */}
      <StatusBanner />

      {/* Metrics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <TotalProvidersCard 
          value={metrics.totalProviders} 
          change={0.12}
        />
        <ValidatedProvidersCard 
          value={metrics.validatedProviders} 
          change={0.08}
        />
        <FlaggedProvidersCard 
          value={metrics.flaggedProviders} 
          change={-0.03}
        />
        <AverageConfidenceCard 
          value={metrics.averageConfidence} 
          change={0.05}
        />
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ValidationStatusChart />
        <ThroughputChart />
        <ConfidenceDistributionChart />
        <AgentPerformanceChart />
      </div>

      {/* Quick Actions */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.4 }}
      >
        <Card>
          <CardHeader>
            <CardTitle className="text-lg font-semibold">Quick Actions</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <Link to="/upload">
                <div className="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors cursor-pointer">
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-medical-100 rounded-lg flex items-center justify-center">
                      <Upload className="w-5 h-5 text-medical-600" />
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-900">Upload Dataset</h3>
                      <p className="text-sm text-gray-500">Upload provider data for validation</p>
                    </div>
                  </div>
                </div>
              </Link>

              <Link to="/console">
                <div className="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors cursor-pointer">
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-success-100 rounded-lg flex items-center justify-center">
                      <Monitor className="w-5 h-5 text-success-600" />
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-900">Live Console</h3>
                      <p className="text-sm text-gray-500">Monitor real-time validation</p>
                    </div>
                  </div>
                </div>
              </Link>

              <Link to="/results">
                <div className="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors cursor-pointer">
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-warning-100 rounded-lg flex items-center justify-center">
                      <FileText className="w-5 h-5 text-warning-600" />
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-900">View Results</h3>
                      <p className="text-sm text-gray-500">Browse validation results</p>
                    </div>
                  </div>
                </div>
              </Link>
            </div>
          </CardContent>
        </Card>
      </motion.div>

      {/* System Status */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.5 }}
      >
        <Card>
          <CardHeader>
            <CardTitle className="text-lg font-semibold">System Status</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="flex items-center space-x-3">
                <div className="w-3 h-3 bg-success-500 rounded-full animate-pulse"></div>
                <div>
                  <p className="font-medium text-gray-900">System Health</p>
                  <p className="text-sm text-gray-500">All systems operational</p>
                </div>
              </div>
              <div className="flex items-center space-x-3">
                <div className="w-3 h-3 bg-success-500 rounded-full"></div>
                <div>
                  <p className="font-medium text-gray-900">Database</p>
                  <p className="text-sm text-gray-500">Connected and healthy</p>
                </div>
              </div>
              <div className="flex items-center space-x-3">
                <div className="w-3 h-3 bg-success-500 rounded-full"></div>
                <div>
                  <p className="font-medium text-gray-900">API Services</p>
                  <p className="text-sm text-gray-500">All endpoints responding</p>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      </motion.div>
    </div>
  )
}
