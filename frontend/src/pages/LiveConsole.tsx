import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'
import { Badge } from '@/components/ui/badge'
import { 
  Play, 
  Pause, 
  Square, 
  RefreshCw,
  Activity,
  CheckCircle,
  AlertTriangle,
  Users
} from 'lucide-react'
import { useValidationStore } from '@/store/validationStore'
import { useWebSocket } from '@/hooks/useWebSocket'
import { formatTimeAgo, formatDuration } from '@/utils/format'

interface LogEntry {
  id: string
  timestamp: string
  level: 'info' | 'warning' | 'error' | 'success'
  message: string
  agent?: string
  providerId?: string
}

export const LiveConsole = () => {
  const { currentRun, isConnected } = useValidationStore()
  const { startValidation, pauseValidation, resumeValidation, stopValidation } = useWebSocket()
  const [logs, setLogs] = useState<LogEntry[]>([])
  const [autoScroll, setAutoScroll] = useState(true)

  // Mock log entries for demonstration
  useEffect(() => {
    const mockLogs: LogEntry[] = [
      {
        id: '1',
        timestamp: new Date(Date.now() - 30000).toISOString(),
        level: 'info',
        message: 'Validation started',
        agent: 'Master Orchestrator'
      },
      {
        id: '2',
        timestamp: new Date(Date.now() - 25000).toISOString(),
        level: 'info',
        message: 'Initializing data validators',
        agent: 'Data Validator'
      },
      {
        id: '3',
        timestamp: new Date(Date.now() - 20000).toISOString(),
        level: 'success',
        message: 'Provider validated successfully',
        agent: 'Data Validator',
        providerId: '1234567890'
      },
      {
        id: '4',
        timestamp: new Date(Date.now() - 15000).toISOString(),
        level: 'warning',
        message: 'Low confidence score detected',
        agent: 'Confidence Engine',
        providerId: '0987654321'
      },
      {
        id: '5',
        timestamp: new Date(Date.now() - 10000).toISOString(),
        level: 'info',
        message: 'Enriching provider data',
        agent: 'Enrichment Agent',
        providerId: '1122334455'
      },
      {
        id: '6',
        timestamp: new Date(Date.now() - 5000).toISOString(),
        level: 'success',
        message: 'Validation completed for batch 1',
        agent: 'Master Orchestrator'
      }
    ]

    setLogs(mockLogs)
  }, [])

  // const addLogEntry = (entry: Omit<LogEntry, 'id'>) => {
  //   const newEntry: LogEntry = {
  //     ...entry,
  //     id: Math.random().toString(36).substr(2, 9)
  //   }
  //   setLogs(prev => [...prev, newEntry])
  // }

  const getLogLevelColor = (level: LogEntry['level']) => {
    switch (level) {
      case 'success':
        return 'text-success-600 bg-success-50 border-success-200'
      case 'warning':
        return 'text-warning-600 bg-warning-50 border-warning-200'
      case 'error':
        return 'text-error-600 bg-error-50 border-error-200'
      default:
        return 'text-gray-600 bg-gray-50 border-gray-200'
    }
  }

  const getLogLevelIcon = (level: LogEntry['level']) => {
    switch (level) {
      case 'success':
        return <CheckCircle className="w-4 h-4" />
      case 'warning':
        return <AlertTriangle className="w-4 h-4" />
      case 'error':
        return <AlertTriangle className="w-4 h-4" />
      default:
        return <Activity className="w-4 h-4" />
    }
  }

  // const getAgentStatus = (agentId: string) => {
  //   if (!currentRun) return 'idle'
  //   const agent = currentRun.agents.find(a => a.id === agentId)
  //   return agent?.status || 'idle'
  // }

  const getAgentStatusColor = (status: string) => {
    switch (status) {
      case 'running':
        return 'bg-success-500 animate-pulse'
      case 'completed':
        return 'bg-success-500'
      case 'failed':
        return 'bg-error-500'
      default:
        return 'bg-gray-400'
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Live Console</h1>
          <p className="text-gray-600 mt-1">
            Real-time validation monitoring and control
          </p>
        </div>
        <div className="flex items-center space-x-3">
          <Badge 
            variant={isConnected ? 'success' : 'error'}
            className="text-sm"
          >
            {isConnected ? 'Connected' : 'Disconnected'}
          </Badge>
        </div>
      </div>

      {/* Control Panel */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
      >
        <Card>
          <CardHeader>
            <CardTitle className="text-lg font-semibold">Validation Control</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                {currentRun?.status === 'idle' || !currentRun ? (
                  <Button
                    onClick={() => startValidation({})}
                    className="bg-medical-500 hover:bg-medical-600 text-white"
                    disabled={!isConnected}
                  >
                    <Play className="w-4 h-4 mr-2" />
                    Start Validation
                  </Button>
                ) : currentRun.status === 'running' ? (
                  <>
                    <Button
                      onClick={pauseValidation}
                      variant="outline"
                      className="border-warning-300 text-warning-700 hover:bg-warning-50"
                    >
                      <Pause className="w-4 h-4 mr-2" />
                      Pause
                    </Button>
                    <Button
                      onClick={stopValidation}
                      variant="outline"
                      className="border-error-300 text-error-700 hover:bg-error-50"
                    >
                      <Square className="w-4 h-4 mr-2" />
                      Stop
                    </Button>
                  </>
                ) : currentRun.status === 'paused' ? (
                  <>
                    <Button
                      onClick={resumeValidation}
                      className="bg-success-500 hover:bg-success-600 text-white"
                    >
                      <Play className="w-4 h-4 mr-2" />
                      Resume
                    </Button>
                    <Button
                      onClick={stopValidation}
                      variant="outline"
                      className="border-error-300 text-error-700 hover:bg-error-50"
                    >
                      <Square className="w-4 h-4 mr-2" />
                      Stop
                    </Button>
                  </>
                ) : (
                  <Button
                    onClick={() => startValidation({})}
                    className="bg-medical-500 hover:bg-medical-600 text-white"
                    disabled={!isConnected}
                  >
                    <RefreshCw className="w-4 h-4 mr-2" />
                    Start New Run
                  </Button>
                )}
              </div>

              {currentRun && (
                <div className="flex items-center space-x-4">
                  <div className="text-sm text-gray-600">
                    Progress: {currentRun.progress.toFixed(1)}%
                  </div>
                  {currentRun.estimatedTimeRemaining > 0 && (
                    <div className="text-sm text-gray-600">
                      ETA: {formatDuration(currentRun.estimatedTimeRemaining)}
                    </div>
                  )}
                </div>
              )}
            </div>

            {currentRun && (
              <div className="mt-4">
                <Progress value={currentRun.progress} className="h-2" />
              </div>
            )}
          </CardContent>
        </Card>
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Agent Status */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.3, delay: 0.1 }}
        >
          <Card>
            <CardHeader>
              <CardTitle className="text-lg font-semibold">Agent Status</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {currentRun?.agents.map((agent) => (
                  <div key={agent.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                    <div className="flex items-center space-x-3">
                      <div className={`w-3 h-3 rounded-full ${getAgentStatusColor(agent.status)}`} />
                      <div>
                        <p className="font-medium text-gray-900">{agent.name}</p>
                        <p className="text-sm text-gray-500">
                          {agent.metrics.processed} processed
                        </p>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className="text-sm font-medium text-gray-900">
                        {agent.progress.toFixed(0)}%
                      </p>
                      <p className="text-xs text-gray-500">
                        {formatTimeAgo(agent.lastActivity)}
                      </p>
                    </div>
                  </div>
                )) || (
                  <div className="text-center text-gray-500 py-8">
                    <Users className="w-12 h-12 mx-auto mb-2 text-gray-300" />
                    <p>No active agents</p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </motion.div>

        {/* Live Logs */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3, delay: 0.2 }}
          className="lg:col-span-2"
        >
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle className="text-lg font-semibold">Live Logs</CardTitle>
                <div className="flex items-center space-x-2">
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => setLogs([])}
                  >
                    Clear
                  </Button>
                  <Button
                    size="sm"
                    variant={autoScroll ? "default" : "outline"}
                    onClick={() => setAutoScroll(!autoScroll)}
                  >
                    Auto-scroll
                  </Button>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="h-96 overflow-y-auto bg-gray-900 rounded-lg p-4 font-mono text-sm">
                {logs.length === 0 ? (
                  <div className="text-gray-500 text-center py-8">
                    <Activity className="w-8 h-8 mx-auto mb-2 text-gray-400" />
                    <p>No logs yet</p>
                  </div>
                ) : (
                  <div className="space-y-2">
                    {logs.map((log) => (
                      <motion.div
                        key={log.id}
                        initial={{ opacity: 0, x: -20 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ duration: 0.2 }}
                        className={`flex items-start space-x-3 p-2 rounded border ${getLogLevelColor(log.level)}`}
                      >
                        <div className="flex-shrink-0 mt-0.5">
                          {getLogLevelIcon(log.level)}
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center space-x-2">
                            <span className="text-gray-400">
                              {new Date(log.timestamp).toLocaleTimeString()}
                            </span>
                            {log.agent && (
                              <Badge variant="outline" className="text-xs">
                                {log.agent}
                              </Badge>
                            )}
                            {log.providerId && (
                              <Badge variant="outline" className="text-xs">
                                {log.providerId}
                              </Badge>
                            )}
                          </div>
                          <p className="text-gray-900 mt-1">{log.message}</p>
                        </div>
                      </motion.div>
                    ))}
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </div>

      {/* System Metrics */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.3 }}
      >
        <Card>
          <CardHeader>
            <CardTitle className="text-lg font-semibold">System Metrics</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              <div className="text-center">
                <div className="text-2xl font-bold text-gray-900">
                  {currentRun?.metrics.totalProviders || 0}
                </div>
                <div className="text-sm text-gray-500">Total Providers</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-success-600">
                  {currentRun?.metrics.validatedProviders || 0}
                </div>
                <div className="text-sm text-gray-500">Validated</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-warning-600">
                  {currentRun?.metrics.flaggedProviders || 0}
                </div>
                <div className="text-sm text-gray-500">Flagged</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-medical-600">
                  {currentRun?.metrics.processingSpeed.toFixed(1) || 0}
                </div>
                <div className="text-sm text-gray-500">Providers/min</div>
              </div>
            </div>
          </CardContent>
        </Card>
      </motion.div>
    </div>
  )
}
