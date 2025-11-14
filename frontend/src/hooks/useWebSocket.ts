import { useEffect, useRef } from 'react'
import { io, Socket } from 'socket.io-client'
import { useValidationStore } from '@/store/validationStore'
import toast from 'react-hot-toast'

const WS_URL = import.meta.env.VITE_WS_URL || 'http://localhost:8000'

export const useWebSocket = () => {
  const socketRef = useRef<Socket | null>(null)
  const { 
    isConnected, 
    setConnectionStatus, 
    updateRunStatus, 
    updateRunProgress, 
    updateAgent, 
    addProvider, 
    updateProvider, 
    updateMetrics 
  } = useValidationStore()

  useEffect(() => {
    // Initialize socket connection
    socketRef.current = io(WS_URL, {
      transports: ['websocket'],
      timeout: 20000,
      reconnection: true,
      reconnectionAttempts: 5,
      reconnectionDelay: 1000,
    })

    const socket = socketRef.current

    // Connection events
    socket.on('connect', () => {
      console.log('WebSocket connected')
      setConnectionStatus(true)
      toast.success('Connected to validation system')
    })

    socket.on('disconnect', () => {
      console.log('WebSocket disconnected')
      setConnectionStatus(false)
      toast.error('Disconnected from validation system')
    })

    socket.on('connect_error', (error) => {
      console.error('WebSocket connection error:', error)
      setConnectionStatus(false)
      toast.error('Connection failed')
    })

    // Validation events
    socket.on('validation_started', (data) => {
      console.log('Validation started:', data)
      updateRunStatus('running')
      toast.success('Validation started')
    })

    socket.on('validation_progress', (data) => {
      console.log('Validation progress:', data)
      updateRunProgress(data.progress)
    })

    socket.on('validation_completed', (data) => {
      console.log('Validation completed:', data)
      updateRunStatus('completed')
      toast.success('Validation completed!')
    })

    socket.on('validation_failed', (data) => {
      console.log('Validation failed:', data)
      updateRunStatus('failed')
      toast.error('Validation failed')
    })

    socket.on('validation_paused', (data) => {
      console.log('Validation paused:', data)
      updateRunStatus('paused')
      toast('Validation paused', { icon: '⏸️' })
    })

    socket.on('validation_resumed', (data) => {
      console.log('Validation resumed:', data)
      updateRunStatus('running')
      toast.success('Validation resumed')
    })

    // Agent events
    socket.on('agent_status_update', (data) => {
      console.log('Agent status update:', data)
      updateAgent(data.agentId, {
        status: data.status,
        progress: data.progress,
        lastActivity: new Date().toISOString(),
        metrics: data.metrics
      })
    })

    socket.on('agent_activity', (data) => {
      console.log('Agent activity:', data)
      updateAgent(data.agentId, {
        lastActivity: new Date().toISOString(),
        metrics: data.metrics
      })
    })

    // Provider events
    socket.on('provider_validated', (data) => {
      console.log('Provider validated:', data)
      addProvider(data.provider)
    })

    socket.on('provider_updated', (data) => {
      console.log('Provider updated:', data)
      updateProvider(data.providerId, data.updates)
    })

    // Metrics events
    socket.on('metrics_update', (data) => {
      console.log('Metrics update:', data)
      updateMetrics(data.metrics)
    })

    // System events
    socket.on('system_health', (data) => {
      console.log('System health:', data)
      // Update system health indicators
    })

    socket.on('error', (error) => {
      console.error('WebSocket error:', error)
      toast.error(`System error: ${error.message}`)
    })

    // Cleanup on unmount
    return () => {
      if (socketRef.current) {
        socketRef.current.disconnect()
        socketRef.current = null
      }
    }
  }, [setConnectionStatus, updateRunStatus, updateRunProgress, updateAgent, addProvider, updateProvider, updateMetrics])

  // Manual event emitters
  const startValidation = (data: any) => {
    if (socketRef.current) {
      socketRef.current.emit('start_validation', data)
    }
  }

  const pauseValidation = () => {
    if (socketRef.current) {
      socketRef.current.emit('pause_validation')
    }
  }

  const resumeValidation = () => {
    if (socketRef.current) {
      socketRef.current.emit('resume_validation')
    }
  }

  const stopValidation = () => {
    if (socketRef.current) {
      socketRef.current.emit('stop_validation')
    }
  }

  const requestMetrics = () => {
    if (socketRef.current) {
      socketRef.current.emit('request_metrics')
    }
  }

  return {
    isConnected,
    socket: socketRef.current,
    startValidation,
    pauseValidation,
    resumeValidation,
    stopValidation,
    requestMetrics,
  }
}
