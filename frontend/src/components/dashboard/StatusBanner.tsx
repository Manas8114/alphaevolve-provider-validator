import { motion } from 'framer-motion'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { 
  Play, 
  Pause, 
  Square, 
  RefreshCw,
  Activity,
  AlertCircle,
  CheckCircle,
  Clock
} from 'lucide-react'
import { useValidationStore } from '@/store/validationStore'
import { useWebSocket } from '@/hooks/useWebSocket'
import { formatTimeAgo } from '@/utils/format'

export const StatusBanner = () => {
  const { currentRun, isConnected } = useValidationStore()
  const { startValidation, pauseValidation, resumeValidation, stopValidation } = useWebSocket()

  const getStatusInfo = () => {
    if (!currentRun) {
      return {
        status: 'idle',
        label: 'System Idle',
        color: 'bg-gray-100 text-gray-800 border-gray-200',
        icon: Clock,
        description: 'Ready to start validation'
      }
    }

    switch (currentRun.status) {
      case 'running':
        return {
          status: 'running',
          label: 'Validation Running',
          color: 'bg-success-100 text-success-800 border-success-200',
          icon: Activity,
          description: `Started ${formatTimeAgo(currentRun.startTime || '')}`
        }
      case 'paused':
        return {
          status: 'paused',
          label: 'Validation Paused',
          color: 'bg-warning-100 text-warning-800 border-warning-200',
          icon: Pause,
          description: 'Validation is paused'
        }
      case 'completed':
        return {
          status: 'completed',
          label: 'Validation Complete',
          color: 'bg-success-100 text-success-800 border-success-200',
          icon: CheckCircle,
          description: `Completed ${formatTimeAgo(currentRun.endTime || '')}`
        }
      case 'failed':
        return {
          status: 'failed',
          label: 'Validation Failed',
          color: 'bg-error-100 text-error-800 border-error-200',
          icon: AlertCircle,
          description: 'Validation encountered an error'
        }
      default:
        return {
          status: 'idle',
          label: 'System Idle',
          color: 'bg-gray-100 text-gray-800 border-gray-200',
          icon: Clock,
          description: 'Ready to start validation'
        }
    }
  }

  const statusInfo = getStatusInfo()
  const StatusIcon = statusInfo.icon

  const handleStartValidation = () => {
    // Mock data for demonstration
    const mockData = {
      providers: [
        { id: '1', name: 'Dr. John Smith', npi: '1234567890', specialty: 'Cardiology' },
        { id: '2', name: 'Dr. Jane Doe', npi: '0987654321', specialty: 'Dermatology' }
      ],
      options: {
        mode: 'mock',
        confidence_threshold: 0.8,
        max_retries: 3
      }
    }
    startValidation(mockData)
  }

  const handlePauseValidation = () => {
    if (currentRun?.status === 'running') {
      pauseValidation()
    } else if (currentRun?.status === 'paused') {
      resumeValidation()
    }
  }

  const handleStopValidation = () => {
    stopValidation()
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="mb-6"
    >
      <div className={`rounded-lg border-2 p-4 ${statusInfo.color}`}>
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <StatusIcon className="w-6 h-6" />
            <div>
              <h3 className="text-lg font-semibold">{statusInfo.label}</h3>
              <p className="text-sm opacity-80">{statusInfo.description}</p>
            </div>
          </div>

          <div className="flex items-center space-x-3">
            {/* Connection Status */}
            <Badge 
              variant={isConnected ? 'success' : 'error'}
              className="text-xs"
            >
              {isConnected ? 'Connected' : 'Disconnected'}
            </Badge>

            {/* Action Buttons */}
            <div className="flex items-center space-x-2">
              {currentRun?.status === 'idle' || !currentRun ? (
                <Button
                  onClick={handleStartValidation}
                  className="bg-medical-500 hover:bg-medical-600 text-white"
                  disabled={!isConnected}
                >
                  <Play className="w-4 h-4 mr-2" />
                  Start Validation
                </Button>
              ) : currentRun.status === 'running' ? (
                <>
                  <Button
                    onClick={handlePauseValidation}
                    variant="outline"
                    className="border-warning-300 text-warning-700 hover:bg-warning-50"
                  >
                    <Pause className="w-4 h-4 mr-2" />
                    Pause
                  </Button>
                  <Button
                    onClick={handleStopValidation}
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
                    onClick={handlePauseValidation}
                    className="bg-success-500 hover:bg-success-600 text-white"
                  >
                    <Play className="w-4 h-4 mr-2" />
                    Resume
                  </Button>
                  <Button
                    onClick={handleStopValidation}
                    variant="outline"
                    className="border-error-300 text-error-700 hover:bg-error-50"
                  >
                    <Square className="w-4 h-4 mr-2" />
                    Stop
                  </Button>
                </>
              ) : (
                <Button
                  onClick={handleStartValidation}
                  className="bg-medical-500 hover:bg-medical-600 text-white"
                  disabled={!isConnected}
                >
                  <RefreshCw className="w-4 h-4 mr-2" />
                  Start New Run
                </Button>
              )}
            </div>
          </div>
        </div>

        {/* Progress Bar */}
        {currentRun && currentRun.status === 'running' && (
          <div className="mt-4">
            <div className="flex justify-between text-sm text-gray-600 mb-2">
              <span>Progress</span>
              <span>{currentRun.progress.toFixed(1)}%</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <motion.div
                className="bg-medical-500 h-2 rounded-full"
                initial={{ width: 0 }}
                animate={{ width: `${currentRun.progress}%` }}
                transition={{ duration: 0.5 }}
              />
            </div>
            {currentRun.estimatedTimeRemaining > 0 && (
              <p className="text-xs text-gray-500 mt-1">
                Estimated time remaining: {Math.ceil(currentRun.estimatedTimeRemaining / 60)} minutes
              </p>
            )}
          </div>
        )}
      </div>
    </motion.div>
  )
}
