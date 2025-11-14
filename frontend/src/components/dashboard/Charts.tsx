import { motion } from 'framer-motion'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { 
  PieChart, 
  Pie, 
  Cell, 
  ResponsiveContainer, 
  LineChart, 
  Line, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend,
  BarChart,
  Bar
} from 'recharts'
import { useValidationStore } from '@/store/validationStore'

// const COLORS = {
//   valid: '#22c55e',
//   flagged: '#f59e0b',
//   pending: '#6b7280',
//   error: '#ef4444'
// }

const STATUS_COLORS = {
  valid: '#22c55e',
  flagged: '#f59e0b',
  pending: '#6b7280',
  error: '#ef4444'
}

export const ValidationStatusChart = () => {
  const { getValidationSummary } = useValidationStore()
  const summary = getValidationSummary()

  const data = [
    { name: 'Valid', value: summary.valid, color: STATUS_COLORS.valid },
    { name: 'Flagged', value: summary.flagged, color: STATUS_COLORS.flagged },
    { name: 'Pending', value: summary.pending, color: STATUS_COLORS.pending },
    { name: 'Error', value: summary.error, color: STATUS_COLORS.error }
  ].filter(item => item.value > 0)

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.3 }}
    >
      <Card>
        <CardHeader>
          <CardTitle className="text-lg font-semibold">Validation Status</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {data.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  )
}

export const ThroughputChart = () => {
  // const { metrics } = useValidationStore()

  // Mock data for demonstration
  const data = [
    { time: '00:00', providers: 0 },
    { time: '01:00', providers: 15 },
    { time: '02:00', providers: 32 },
    { time: '03:00', providers: 48 },
    { time: '04:00', providers: 65 },
    { time: '05:00', providers: 78 },
    { time: '06:00', providers: 92 },
    { time: '07:00', providers: 105 },
    { time: '08:00', providers: 118 },
    { time: '09:00', providers: 132 },
    { time: '10:00', providers: 145 },
    { time: '11:00', providers: 158 },
    { time: '12:00', providers: 170 }
  ]

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.3, delay: 0.1 }}
    >
      <Card>
        <CardHeader>
          <CardTitle className="text-lg font-semibold">Validation Throughput</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="time" />
                <YAxis />
                <Tooltip />
                <Line 
                  type="monotone" 
                  dataKey="providers" 
                  stroke="#0ea5e9" 
                  strokeWidth={2}
                  dot={{ fill: '#0ea5e9', strokeWidth: 2, r: 4 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  )
}

export const ConfidenceDistributionChart = () => {
  const { providers } = useValidationStore()

  // Group providers by confidence ranges
  const confidenceRanges = [
    { range: '0-20%', count: 0, color: '#ef4444' },
    { range: '21-40%', count: 0, color: '#f59e0b' },
    { range: '41-60%', count: 0, color: '#eab308' },
    { range: '61-80%', count: 0, color: '#22c55e' },
    { range: '81-100%', count: 0, color: '#16a34a' }
  ]

  providers.forEach(provider => {
    const confidence = provider.confidence * 100
    if (confidence <= 20) confidenceRanges[0].count++
    else if (confidence <= 40) confidenceRanges[1].count++
    else if (confidence <= 60) confidenceRanges[2].count++
    else if (confidence <= 80) confidenceRanges[3].count++
    else confidenceRanges[4].count++
  })

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.3, delay: 0.2 }}
    >
      <Card>
        <CardHeader>
          <CardTitle className="text-lg font-semibold">Confidence Distribution</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={confidenceRanges}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="range" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#0ea5e9" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  )
}

export const AgentPerformanceChart = () => {
  const { currentRun } = useValidationStore()

  if (!currentRun) {
    return (
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.3, delay: 0.3 }}
      >
        <Card>
          <CardHeader>
            <CardTitle className="text-lg font-semibold">Agent Performance</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-64 flex items-center justify-center text-gray-500">
              No active validation run
            </div>
          </CardContent>
        </Card>
      </motion.div>
    )
  }

  const agentData = currentRun.agents.map(agent => ({
    name: agent.name,
    processed: agent.metrics.processed,
    successful: agent.metrics.successful,
    failed: agent.metrics.failed,
    avgTime: agent.metrics.avgTime
  }))

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.3, delay: 0.3 }}
    >
      <Card>
        <CardHeader>
          <CardTitle className="text-lg font-semibold">Agent Performance</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={agentData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="successful" stackId="a" fill="#22c55e" name="Successful" />
                <Bar dataKey="failed" stackId="a" fill="#ef4444" name="Failed" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  )
}
