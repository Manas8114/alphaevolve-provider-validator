import { create } from 'zustand'
import { devtools } from 'zustand/middleware'

export interface Provider {
  id: string
  name: string
  npi: string
  specialty: string
  city: string
  state: string
  confidence: number
  status: 'valid' | 'flagged' | 'pending' | 'error'
  lastUpdated: string
  validationResults: ValidationResult[]
}

export interface ValidationResult {
  field: string
  isValid: boolean
  confidence: number
  sources: string[]
  errors: string[]
  warnings: string[]
}

export interface Agent {
  id: string
  name: string
  status: 'idle' | 'running' | 'completed' | 'failed'
  progress: number
  lastActivity: string
  metrics: {
    processed: number
    successful: number
    failed: number
    avgTime: number
  }
}

export interface ValidationMetrics {
  totalProviders: number
  validatedProviders: number
  flaggedProviders: number
  averageConfidence: number
  processingSpeed: number
  accuracy: number
  uptime: number
}

export interface ValidationRun {
  id: string
  status: 'idle' | 'running' | 'completed' | 'paused' | 'failed'
  startTime: string | null
  endTime: string | null
  progress: number
  estimatedTimeRemaining: number
  agents: Agent[]
  metrics: ValidationMetrics
}

interface ValidationStore {
  // State
  currentRun: ValidationRun | null
  providers: Provider[]
  metrics: ValidationMetrics
  isConnected: boolean
  
  // Actions
  setCurrentRun: (run: ValidationRun | null) => void
  updateRunStatus: (status: ValidationRun['status']) => void
  updateRunProgress: (progress: number) => void
  updateAgent: (agentId: string, updates: Partial<Agent>) => void
  addProvider: (provider: Provider) => void
  updateProvider: (id: string, updates: Partial<Provider>) => void
  setProviders: (providers: Provider[]) => void
  updateMetrics: (metrics: Partial<ValidationMetrics>) => void
  setConnectionStatus: (connected: boolean) => void
  
  // Computed
  getProvidersByStatus: (status: Provider['status']) => Provider[]
  getAgentById: (id: string) => Agent | undefined
  getValidationSummary: () => {
    total: number
    valid: number
    flagged: number
    pending: number
    error: number
  }
}

export const useValidationStore = create<ValidationStore>()(
  devtools(
    (set, get) => ({
      // Initial state
      currentRun: null,
      providers: [],
      metrics: {
        totalProviders: 0,
        validatedProviders: 0,
        flaggedProviders: 0,
        averageConfidence: 0,
        processingSpeed: 0,
        accuracy: 0,
        uptime: 0,
      },
      isConnected: false,

      // Actions
      setCurrentRun: (run) => set({ currentRun: run }),
      
      updateRunStatus: (status) => set((state) => ({
        currentRun: state.currentRun ? { ...state.currentRun, status } : null
      })),
      
      updateRunProgress: (progress) => set((state) => ({
        currentRun: state.currentRun ? { ...state.currentRun, progress } : null
      })),
      
      updateAgent: (agentId, updates) => set((state) => {
        if (!state.currentRun) return state
        
        const updatedAgents = state.currentRun.agents.map(agent =>
          agent.id === agentId ? { ...agent, ...updates } : agent
        )
        
        return {
          currentRun: {
            ...state.currentRun,
            agents: updatedAgents
          }
        }
      }),
      
      addProvider: (provider) => set((state) => ({
        providers: [...state.providers, provider]
      })),
      
      updateProvider: (id, updates) => set((state) => ({
        providers: state.providers.map(provider =>
          provider.id === id ? { ...provider, ...updates } : provider
        )
      })),
      
      setProviders: (providers) => set({ providers }),
      
      updateMetrics: (metrics) => set((state) => ({
        metrics: { ...state.metrics, ...metrics }
      })),
      
      setConnectionStatus: (connected) => set({ isConnected: connected }),

      // Computed getters
      getProvidersByStatus: (status) => {
        return get().providers.filter(provider => provider.status === status)
      },
      
      getAgentById: (id) => {
        return get().currentRun?.agents.find(agent => agent.id === id)
      },
      
      getValidationSummary: () => {
        const providers = get().providers
        return {
          total: providers.length,
          valid: providers.filter(p => p.status === 'valid').length,
          flagged: providers.filter(p => p.status === 'flagged').length,
          pending: providers.filter(p => p.status === 'pending').length,
          error: providers.filter(p => p.status === 'error').length,
        }
      },
    }),
    {
      name: 'validation-store',
    }
  )
)
