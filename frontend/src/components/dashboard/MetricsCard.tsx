import { motion } from 'framer-motion'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { 
  TrendingUp, 
  TrendingDown, 
  Minus,
  Activity,
  Users,
  AlertTriangle,
  CheckCircle
} from 'lucide-react'
import { formatNumber, formatPercentage } from '@/utils/format'

interface MetricsCardProps {
  title: string
  value: string | number
  change?: number
  changeType?: 'increase' | 'decrease' | 'neutral'
  icon: React.ComponentType<{ className?: string }>
  description?: string
  status?: 'success' | 'warning' | 'error' | 'neutral'
  // trend?: number[]
}

export const MetricsCard = ({
  title,
  value,
  change,
  changeType = 'neutral',
  icon: Icon,
  description,
  status = 'neutral',
  // trend
}: MetricsCardProps) => {
  const getStatusColor = () => {
    switch (status) {
      case 'success':
        return 'border-success-200 bg-success-50'
      case 'warning':
        return 'border-warning-200 bg-warning-50'
      case 'error':
        return 'border-error-200 bg-error-50'
      default:
        return 'border-gray-200 bg-white'
    }
  }

  const getIconColor = () => {
    switch (status) {
      case 'success':
        return 'text-success-600'
      case 'warning':
        return 'text-warning-600'
      case 'error':
        return 'text-error-600'
      default:
        return 'text-gray-600'
    }
  }

  const getChangeIcon = () => {
    switch (changeType) {
      case 'increase':
        return <TrendingUp className="w-3 h-3 text-success-500" />
      case 'decrease':
        return <TrendingDown className="w-3 h-3 text-error-500" />
      default:
        return <Minus className="w-3 h-3 text-gray-400" />
    }
  }

  const getChangeColor = () => {
    switch (changeType) {
      case 'increase':
        return 'text-success-600'
      case 'decrease':
        return 'text-error-600'
      default:
        return 'text-gray-500'
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
    >
      <Card className={`${getStatusColor()} transition-all duration-200 hover:shadow-md`}>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium text-gray-600">
            {title}
          </CardTitle>
          <Icon className={`h-4 w-4 ${getIconColor()}`} />
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold text-gray-900">
            {typeof value === 'number' ? formatNumber(value) : value}
          </div>
          {description && (
            <p className="text-xs text-gray-500 mt-1">{description}</p>
          )}
          {change !== undefined && (
            <div className="flex items-center mt-2">
              <div className={`flex items-center space-x-1 ${getChangeColor()}`}>
                {getChangeIcon()}
                <span className="text-xs font-medium">
                  {changeType === 'increase' ? '+' : changeType === 'decrease' ? '-' : ''}
                  {formatPercentage(Math.abs(change))}
                </span>
              </div>
              <span className="text-xs text-gray-500 ml-1">vs last run</span>
            </div>
          )}
        </CardContent>
      </Card>
    </motion.div>
  )
}

// Specialized metric cards
export const TotalProvidersCard = ({ value, change }: { value: number; change?: number }) => (
  <MetricsCard
    title="Total Providers"
    value={value}
    change={change}
    changeType={change && change > 0 ? 'increase' : 'neutral'}
    icon={Users}
    description="Providers in dataset"
    status="neutral"
  />
)

export const ValidatedProvidersCard = ({ value, change }: { value: number; change?: number }) => (
  <MetricsCard
    title="Validated"
    value={value}
    change={change}
    changeType={change && change > 0 ? 'increase' : 'neutral'}
    icon={CheckCircle}
    description="Successfully validated"
    status="success"
  />
)

export const FlaggedProvidersCard = ({ value, change }: { value: number; change?: number }) => (
  <MetricsCard
    title="Flagged"
    value={value}
    change={change}
    changeType={change && change > 0 ? 'increase' : 'neutral'}
    icon={AlertTriangle}
    description="Requires review"
    status="warning"
  />
)

export const AverageConfidenceCard = ({ value, change }: { value: number; change?: number }) => (
  <MetricsCard
    title="Avg. Confidence"
    value={`${(value * 100).toFixed(1)}%`}
    change={change}
    changeType={change && change > 0 ? 'increase' : 'neutral'}
    icon={Activity}
    description="Overall confidence score"
    status={value > 0.8 ? 'success' : value > 0.6 ? 'warning' : 'error'}
  />
)
