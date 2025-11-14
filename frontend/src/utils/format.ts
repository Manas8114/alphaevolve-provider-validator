import { format, formatDistanceToNow } from 'date-fns'

export const formatDate = (date: string | Date) => {
  return format(new Date(date), 'MMM dd, yyyy')
}

export const formatDateTime = (date: string | Date) => {
  return format(new Date(date), 'MMM dd, yyyy HH:mm')
}

export const formatTimeAgo = (date: string | Date) => {
  return formatDistanceToNow(new Date(date), { addSuffix: true })
}

export const formatNumber = (num: number) => {
  return new Intl.NumberFormat('en-US').format(num)
}

export const formatPercentage = (num: number) => {
  return `${(num * 100).toFixed(1)}%`
}

export const formatConfidence = (confidence: number) => {
  if (confidence >= 0.9) return 'Very High'
  if (confidence >= 0.8) return 'High'
  if (confidence >= 0.6) return 'Medium'
  if (confidence >= 0.4) return 'Low'
  return 'Very Low'
}

export const getConfidenceColor = (confidence: number) => {
  if (confidence >= 0.9) return 'text-success-600 bg-success-50'
  if (confidence >= 0.8) return 'text-success-500 bg-success-50'
  if (confidence >= 0.6) return 'text-warning-600 bg-warning-50'
  if (confidence >= 0.4) return 'text-warning-500 bg-warning-50'
  return 'text-error-600 bg-error-50'
}

export const getStatusColor = (status: string) => {
  switch (status) {
    case 'valid':
      return 'text-success-600 bg-success-50 border-success-200'
    case 'flagged':
      return 'text-warning-600 bg-warning-50 border-warning-200'
    case 'pending':
      return 'text-gray-600 bg-gray-50 border-gray-200'
    case 'error':
      return 'text-error-600 bg-error-50 border-error-200'
    default:
      return 'text-gray-600 bg-gray-50 border-gray-200'
  }
}

export const formatFileSize = (bytes: number) => {
  if (bytes === 0) return '0 Bytes'
  
  const k = 1024
  const sizes = ['Bytes', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

export const formatDuration = (seconds: number) => {
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  const secs = Math.floor(seconds % 60)
  
  if (hours > 0) {
    return `${hours}h ${minutes}m ${secs}s`
  } else if (minutes > 0) {
    return `${minutes}m ${secs}s`
  } else {
    return `${secs}s`
  }
}
