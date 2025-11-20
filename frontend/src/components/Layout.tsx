import { Link, useLocation } from 'react-router-dom'
import { LayoutDashboard, Bot, Workflow, Plug, BarChart3, FileText, Store, Activity, Sparkles, LogOut } from 'lucide-react'
import { useAuthStore } from '../store/authStore'
import { SearchBar } from './SearchBar'

interface LayoutProps {
  children: React.ReactNode
}

const navigation = [
  { name: 'Dashboard', href: '/', icon: LayoutDashboard },
  { name: 'Agents', href: '/agents', icon: Bot },
  { name: 'AI Assistant', href: '/ai-assistant', icon: Sparkles },
  { name: 'Templates', href: '/templates', icon: FileText },
  { name: 'Marketplace', href: '/marketplace', icon: Store },
  { name: 'Workflows', href: '/workflows', icon: Workflow },
  { name: 'Activity', href: '/activity', icon: Activity },
  { name: 'Integrations', href: '/integrations', icon: Plug },
  { name: 'Analytics', href: '/analytics', icon: BarChart3 },
]

export function Layout({ children }: LayoutProps) {
  const location = useLocation()
  const { logout } = useAuthStore()

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="flex">
        {/* Sidebar */}
        <div className="w-64 bg-white border-r border-gray-200 min-h-screen">
          <div className="p-6">
            <h1 className="text-2xl font-bold text-primary-600">AgentForge</h1>
            <p className="text-sm text-gray-500 mt-1">AI Agent Platform</p>
          </div>
          <nav className="mt-8">
            {navigation.map((item) => {
              const Icon = item.icon
              const isActive = location.pathname === item.href
              return (
                <Link
                  key={item.name}
                  to={item.href}
                  className={`flex items-center px-6 py-3 text-sm font-medium ${
                    isActive
                      ? 'bg-primary-50 text-primary-700 border-r-2 border-primary-600'
                      : 'text-gray-700 hover:bg-gray-50'
                  }`}
                >
                  <Icon className="w-5 h-5 mr-3" />
                  {item.name}
                </Link>
              )
            })}
          </nav>
          <div className="absolute bottom-0 w-64 p-6 border-t border-gray-200">
            <button
              onClick={logout}
              className="flex items-center w-full px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 rounded-md"
            >
              <LogOut className="w-5 h-5 mr-3" />
              Logout
            </button>
          </div>
        </div>

        {/* Main content */}
        <div className="flex-1">
          <div className="bg-white border-b border-gray-200 p-4">
            <SearchBar />
          </div>
          <main className="p-8">{children}</main>
        </div>
      </div>
    </div>
  )
}

