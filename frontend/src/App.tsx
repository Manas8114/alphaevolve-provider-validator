import { Routes, Route } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Layout } from '@/components/layout/Layout'
import { Dashboard } from '@/pages/Dashboard'
import { Upload } from '@/pages/Upload'
import { LiveConsole } from '@/pages/LiveConsole'
import { Results } from '@/pages/Results'
import { Settings } from '@/pages/Settings'
import { useWebSocket } from '@/hooks/useWebSocket'

function App() {
  const { isConnected } = useWebSocket()

  return (
    <div className="min-h-screen bg-gray-50">
      <Layout>
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.3 }}
        >
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/upload" element={<Upload />} />
            <Route path="/console" element={<LiveConsole />} />
            <Route path="/results" element={<Results />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </motion.div>
      </Layout>
      
      {/* WebSocket Connection Status */}
      <div className="fixed bottom-4 right-4 z-50">
        <div className={`flex items-center space-x-2 px-3 py-2 rounded-full text-sm font-medium ${
          isConnected 
            ? 'bg-success-100 text-success-800 border border-success-200' 
            : 'bg-error-100 text-error-800 border border-error-200'
        }`}>
          <div className={`w-2 h-2 rounded-full ${
            isConnected ? 'bg-success-500 animate-pulse' : 'bg-error-500'
          }`} />
          {isConnected ? 'Live' : 'Disconnected'}
        </div>
      </div>
    </div>
  )
}

export default App
