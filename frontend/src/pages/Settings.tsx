import { useState } from 'react'
import { motion } from 'framer-motion'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { 
  Save, 
  RefreshCw, 
  Key, 
  Bell,
  Shield,
  Zap
} from 'lucide-react'
import toast from 'react-hot-toast'

export const Settings = () => {
  const [settings, setSettings] = useState({
    validation: {
      confidence_threshold: 0.8,
      max_retries: 3,
      timeout: 30,
      npi_required: true,
      npi_format: '10 digits',
      npi_checksum: true,
      address_required: true,
      validate_geocoding: true,
      require_zip: true,
      phone_required: true,
      phone_format: 'E.164',
      validate_carrier: false
    },
    api: {
      rate_limit: 60,
      concurrent_requests: 10,
      request_timeout: 30,
      retry_attempts: 3
    },
    notifications: {
      email: true,
      webhook: false,
      email_address: '',
      webhook_url: ''
    },
    security: {
      encryption: true,
      audit_logging: true,
      session_timeout: 30,
      two_factor: false
    }
  })

  const [apiKeys, setApiKeys] = useState({
    npi_registry: '',
    google_maps: '',
    twilio: '',
    openai: ''
  })

  const handleSave = () => {
    // Mock save functionality
    toast.success('Settings saved successfully!')
  }

  const handleReset = () => {
    // Mock reset functionality
    toast.success('Settings reset to defaults!')
  }

  const handleTestConnection = (service: string) => {
    // Mock connection test
    toast.success(`${service} connection test successful!`)
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Settings</h1>
          <p className="text-gray-600 mt-1">
            Configure system settings and preferences
          </p>
        </div>
        <div className="flex items-center space-x-3">
          <Button onClick={handleReset} variant="outline">
            <RefreshCw className="w-4 h-4 mr-2" />
            Reset
          </Button>
          <Button onClick={handleSave} className="bg-medical-500 hover:bg-medical-600 text-white">
            <Save className="w-4 h-4 mr-2" />
            Save Settings
          </Button>
        </div>
      </div>

      {/* System Status */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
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

      {/* Validation Rules */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.1 }}
      >
        <Card>
          <CardHeader>
            <CardTitle className="text-lg font-semibold flex items-center space-x-2">
              <Shield className="w-5 h-5" />
              <span>Validation Rules</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            {/* NPI Validation */}
            <div>
              <h4 className="font-medium text-gray-900 mb-3">NPI Validation</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    id="npi_required"
                    checked={settings.validation.npi_required}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      validation: { ...prev.validation, npi_required: e.target.checked }
                    }))}
                    className="rounded border-gray-300"
                  />
                  <label htmlFor="npi_required" className="text-sm text-gray-700">NPI Required</label>
                </div>
                <div className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    id="npi_checksum"
                    checked={settings.validation.npi_checksum}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      validation: { ...prev.validation, npi_checksum: e.target.checked }
                    }))}
                    className="rounded border-gray-300"
                  />
                  <label htmlFor="npi_checksum" className="text-sm text-gray-700">Validate NPI Checksum</label>
                </div>
                <div>
                  <label className="text-sm font-medium text-gray-700">NPI Format</label>
                  <select
                    value={settings.validation.npi_format}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      validation: { ...prev.validation, npi_format: e.target.value }
                    }))}
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-medical-500 focus:border-medical-500"
                  >
                    <option value="10 digits">10 digits</option>
                    <option value="10 digits with dashes">10 digits with dashes</option>
                  </select>
                </div>
                <div>
                  <label className="text-sm font-medium text-gray-700">Confidence Threshold</label>
                  <input
                    type="range"
                    min="0"
                    max="1"
                    step="0.1"
                    value={settings.validation.confidence_threshold}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      validation: { ...prev.validation, confidence_threshold: parseFloat(e.target.value) }
                    }))}
                    className="mt-1 w-full"
                  />
                  <span className="text-sm text-gray-500">
                    {(settings.validation.confidence_threshold * 100).toFixed(0)}%
                  </span>
                </div>
              </div>
            </div>

            {/* Address Validation */}
            <div>
              <h4 className="font-medium text-gray-900 mb-3">Address Validation</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    id="address_required"
                    checked={settings.validation.address_required}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      validation: { ...prev.validation, address_required: e.target.checked }
                    }))}
                    className="rounded border-gray-300"
                  />
                  <label htmlFor="address_required" className="text-sm text-gray-700">Address Required</label>
                </div>
                <div className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    id="validate_geocoding"
                    checked={settings.validation.validate_geocoding}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      validation: { ...prev.validation, validate_geocoding: e.target.checked }
                    }))}
                    className="rounded border-gray-300"
                  />
                  <label htmlFor="validate_geocoding" className="text-sm text-gray-700">Validate Geocoding</label>
                </div>
                <div className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    id="require_zip"
                    checked={settings.validation.require_zip}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      validation: { ...prev.validation, require_zip: e.target.checked }
                    }))}
                    className="rounded border-gray-300"
                  />
                  <label htmlFor="require_zip" className="text-sm text-gray-700">Require ZIP Code</label>
                </div>
              </div>
            </div>

            {/* Phone Validation */}
            <div>
              <h4 className="font-medium text-gray-900 mb-3">Phone Validation</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    id="phone_required"
                    checked={settings.validation.phone_required}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      validation: { ...prev.validation, phone_required: e.target.checked }
                    }))}
                    className="rounded border-gray-300"
                  />
                  <label htmlFor="phone_required" className="text-sm text-gray-700">Phone Required</label>
                </div>
                <div className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    id="validate_carrier"
                    checked={settings.validation.validate_carrier}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      validation: { ...prev.validation, validate_carrier: e.target.checked }
                    }))}
                    className="rounded border-gray-300"
                  />
                  <label htmlFor="validate_carrier" className="text-sm text-gray-700">Validate Carrier</label>
                </div>
                <div>
                  <label className="text-sm font-medium text-gray-700">Phone Format</label>
                  <select
                    value={settings.validation.phone_format}
                    onChange={(e) => setSettings(prev => ({
                      ...prev,
                      validation: { ...prev.validation, phone_format: e.target.value }
                    }))}
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-medical-500 focus:border-medical-500"
                  >
                    <option value="E.164">E.164</option>
                    <option value="US Format">US Format</option>
                    <option value="Any">Any</option>
                  </select>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      </motion.div>

      {/* API Settings */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.2 }}
      >
        <Card>
          <CardHeader>
            <CardTitle className="text-lg font-semibold flex items-center space-x-2">
              <Key className="w-5 h-5" />
              <span>API Keys</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="text-sm font-medium text-gray-700">NPI Registry API Key</label>
                <div className="flex space-x-2 mt-1">
                  <input
                    type="password"
                    value={apiKeys.npi_registry}
                    onChange={(e) => setApiKeys(prev => ({ ...prev, npi_registry: e.target.value }))}
                    className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:ring-medical-500 focus:border-medical-500"
                    placeholder="Enter API key"
                  />
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => handleTestConnection('NPI Registry')}
                  >
                    Test
                  </Button>
                </div>
              </div>
              <div>
                <label className="text-sm font-medium text-gray-700">Google Maps API Key</label>
                <div className="flex space-x-2 mt-1">
                  <input
                    type="password"
                    value={apiKeys.google_maps}
                    onChange={(e) => setApiKeys(prev => ({ ...prev, google_maps: e.target.value }))}
                    className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:ring-medical-500 focus:border-medical-500"
                    placeholder="Enter API key"
                  />
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => handleTestConnection('Google Maps')}
                  >
                    Test
                  </Button>
                </div>
              </div>
              <div>
                <label className="text-sm font-medium text-gray-700">Twilio API Key</label>
                <div className="flex space-x-2 mt-1">
                  <input
                    type="password"
                    value={apiKeys.twilio}
                    onChange={(e) => setApiKeys(prev => ({ ...prev, twilio: e.target.value }))}
                    className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:ring-medical-500 focus:border-medical-500"
                    placeholder="Enter API key"
                  />
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => handleTestConnection('Twilio')}
                  >
                    Test
                  </Button>
                </div>
              </div>
              <div>
                <label className="text-sm font-medium text-gray-700">OpenAI API Key</label>
                <div className="flex space-x-2 mt-1">
                  <input
                    type="password"
                    value={apiKeys.openai}
                    onChange={(e) => setApiKeys(prev => ({ ...prev, openai: e.target.value }))}
                    className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:ring-medical-500 focus:border-medical-500"
                    placeholder="Enter API key"
                  />
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => handleTestConnection('OpenAI')}
                  >
                    Test
                  </Button>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      </motion.div>

      {/* Rate Limiting */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.3 }}
      >
        <Card>
          <CardHeader>
            <CardTitle className="text-lg font-semibold flex items-center space-x-2">
              <Zap className="w-5 h-5" />
              <span>Rate Limiting</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="text-sm font-medium text-gray-700">Max Requests per Minute</label>
                <input
                  type="number"
                  value={settings.api.rate_limit}
                  onChange={(e) => setSettings(prev => ({
                    ...prev,
                    api: { ...prev.api, rate_limit: parseInt(e.target.value) }
                  }))}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-medical-500 focus:border-medical-500"
                  min="1"
                  max="1000"
                />
              </div>
              <div>
                <label className="text-sm font-medium text-gray-700">Max Concurrent Requests</label>
                <input
                  type="number"
                  value={settings.api.concurrent_requests}
                  onChange={(e) => setSettings(prev => ({
                    ...prev,
                    api: { ...prev.api, concurrent_requests: parseInt(e.target.value) }
                  }))}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-medical-500 focus:border-medical-500"
                  min="1"
                  max="100"
                />
              </div>
              <div>
                <label className="text-sm font-medium text-gray-700">Request Timeout (seconds)</label>
                <input
                  type="number"
                  value={settings.api.request_timeout}
                  onChange={(e) => setSettings(prev => ({
                    ...prev,
                    api: { ...prev.api, request_timeout: parseInt(e.target.value) }
                  }))}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-medical-500 focus:border-medical-500"
                  min="5"
                  max="300"
                />
              </div>
              <div>
                <label className="text-sm font-medium text-gray-700">Retry Attempts</label>
                <input
                  type="number"
                  value={settings.api.retry_attempts}
                  onChange={(e) => setSettings(prev => ({
                    ...prev,
                    api: { ...prev.api, retry_attempts: parseInt(e.target.value) }
                  }))}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-medical-500 focus:border-medical-500"
                  min="0"
                  max="10"
                />
              </div>
            </div>
          </CardContent>
        </Card>
      </motion.div>

      {/* Notifications */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.4 }}
      >
        <Card>
          <CardHeader>
            <CardTitle className="text-lg font-semibold flex items-center space-x-2">
              <Bell className="w-5 h-5" />
              <span>Notifications</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center space-x-2">
              <input
                type="checkbox"
                id="email_notifications"
                checked={settings.notifications.email}
                onChange={(e) => setSettings(prev => ({
                  ...prev,
                  notifications: { ...prev.notifications, email: e.target.checked }
                }))}
                className="rounded border-gray-300"
              />
              <label htmlFor="email_notifications" className="text-sm text-gray-700">Email Notifications</label>
            </div>
            <div className="flex items-center space-x-2">
              <input
                type="checkbox"
                id="webhook_notifications"
                checked={settings.notifications.webhook}
                onChange={(e) => setSettings(prev => ({
                  ...prev,
                  notifications: { ...prev.notifications, webhook: e.target.checked }
                }))}
                className="rounded border-gray-300"
              />
              <label htmlFor="webhook_notifications" className="text-sm text-gray-700">Webhook Notifications</label>
            </div>
            {settings.notifications.email && (
              <div>
                <label className="text-sm font-medium text-gray-700">Email Address</label>
                <input
                  type="email"
                  value={settings.notifications.email_address}
                  onChange={(e) => setSettings(prev => ({
                    ...prev,
                    notifications: { ...prev.notifications, email_address: e.target.value }
                  }))}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-medical-500 focus:border-medical-500"
                  placeholder="Enter email address"
                />
              </div>
            )}
            {settings.notifications.webhook && (
              <div>
                <label className="text-sm font-medium text-gray-700">Webhook URL</label>
                <input
                  type="url"
                  value={settings.notifications.webhook_url}
                  onChange={(e) => setSettings(prev => ({
                    ...prev,
                    notifications: { ...prev.notifications, webhook_url: e.target.value }
                  }))}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-medical-500 focus:border-medical-500"
                  placeholder="Enter webhook URL"
                />
              </div>
            )}
          </CardContent>
        </Card>
      </motion.div>
    </div>
  )
}
