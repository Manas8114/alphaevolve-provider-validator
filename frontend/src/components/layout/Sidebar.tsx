import { Link, useLocation } from 'react-router-dom'
import { 
  LayoutDashboard, 
  Upload, 
  Monitor, 
  FileText, 
  Settings,
  Activity,
  Users,
  BarChart3
} from 'lucide-react'
import { cn } from '@/utils/cn'
import { useValidationStore } from '@/store/validationStore'

const navigation = [
  {
    name: 'Dashboard',
    href: '/',
    icon: LayoutDashboard,
    description: 'Overview and metrics'
  },
  {
    name: 'Upload Data',
    href: '/upload',
    icon: Upload,
    description: 'Upload provider datasets'
  },
  {
    name: 'Live Console',
    href: '/console',
    icon: Monitor,
    description: 'Real-time validation'
  },
  {
    name: 'Results',
    href: '/results',
    icon: FileText,
    description: 'Validation results'
  },
  {
    name: 'Settings',
    href: '/settings',
    icon: Settings,
    description: 'System configuration'
  }
]

export const Sidebar = () => {
  const location = useLocation()
  const { currentRun, metrics } = useValidationStore()

  return (
    <div className="hidden md:flex md:w-64 md:flex-col md:fixed md:inset-y-0 md:pt-16">
      <div className="flex-1 flex flex-col min-h-0 bg-white border-r border-gray-200">
        <div className="flex-1 flex flex-col pt-5 pb-4 overflow-y-auto">
          <nav className="mt-5 flex-1 px-2 space-y-1">
            {navigation.map((item) => {
              const isActive = location.pathname === item.href
              return (
                <Link
                  key={item.name}
                  to={item.href}
                  className={cn(
                    'group flex items-center px-2 py-2 text-sm font-medium rounded-md transition-colors',
                    isActive
                      ? 'bg-medical-100 text-medical-900 border-r-2 border-medical-500'
                      : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                  )}
                >
                  <item.icon
                    className={cn(
                      'mr-3 flex-shrink-0 h-5 w-5',
                      isActive ? 'text-medical-500' : 'text-gray-400 group-hover:text-gray-500'
                    )}
                  />
                  <div className="flex-1">
                    <div className="text-sm font-medium">{item.name}</div>
                    <div className="text-xs text-gray-500">{item.description}</div>
                  </div>
                </Link>
              )
            })}
          </nav>
        </div>

        {/* System Status */}
        <div className="flex-shrink-0 flex border-t border-gray-200 p-4">
          <div className="flex-shrink-0 w-full group block">
            <div className="flex items-center">
              <div className="ml-3">
                <p className="text-sm font-medium text-gray-700 group-hover:text-gray-900">
                  System Status
                </p>
                <div className="flex items-center space-x-2 mt-1">
                  <div className="flex items-center space-x-1">
                    <Activity className="w-3 h-3 text-success-500" />
                    <span className="text-xs text-gray-500">
                      {currentRun?.status === 'running' ? 'Active' : 'Idle'}
                    </span>
                  </div>
                  {metrics.totalProviders > 0 && (
                    <div className="flex items-center space-x-1">
                      <Users className="w-3 h-3 text-medical-500" />
                      <span className="text-xs text-gray-500">
                        {metrics.totalProviders}
                      </span>
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
