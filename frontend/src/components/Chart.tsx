import { useMemo } from 'react'
import { TrendingUp, TrendingDown } from 'lucide-react'

interface ChartDataPoint {
  label: string
  value: number
  color?: string
}

interface ChartProps {
  data: ChartDataPoint[]
  title?: string
  type?: 'line' | 'bar' | 'area'
  height?: number
}

export function Chart({ data, title, type = 'line', height = 200 }: ChartProps) {
  const maxValue = useMemo(() => Math.max(...data.map(d => d.value)), [data])
  const minValue = useMemo(() => Math.min(...data.map(d => d.value)), [data])
  const range = maxValue - minValue || 1

  const getBarHeight = (value: number) => {
    return ((value - minValue) / range) * 100
  }

  const getLinePath = () => {
    if (data.length === 0) return ''
    const width = 100 / (data.length - 1 || 1)
    const points = data.map((point, index) => {
      const x = index * width
      const y = 100 - getBarHeight(point.value)
      return `${x},${y}`
    })
    return `M ${points.join(' L ')}`
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      {title && (
        <h3 className="text-lg font-semibold text-gray-900 mb-4">{title}</h3>
      )}
      <div className="relative" style={{ height: `${height}px` }}>
        {type === 'bar' && (
          <div className="flex items-end justify-between h-full space-x-2">
            {data.map((point, index) => (
              <div key={index} className="flex-1 flex flex-col items-center">
                <div
                  className="w-full rounded-t transition-all hover:opacity-80"
                  style={{
                    height: `${getBarHeight(point.value)}%`,
                    backgroundColor: point.color || '#3b82f6',
                  }}
                  title={`${point.label}: ${point.value}`}
                />
                <span className="text-xs text-gray-500 mt-2 truncate w-full text-center">
                  {point.label}
                </span>
              </div>
            ))}
          </div>
        )}
        {type === 'line' && (
          <svg className="w-full h-full" viewBox="0 0 100 100" preserveAspectRatio="none">
            <path
              d={getLinePath()}
              fill="none"
              stroke="#3b82f6"
              strokeWidth="0.5"
            />
            {data.map((point, index) => {
              const width = 100 / (data.length - 1 || 1)
              const x = index * width
              const y = 100 - getBarHeight(point.value)
              return (
                <circle
                  key={index}
                  cx={x}
                  cy={y}
                  r="1"
                  fill="#3b82f6"
                />
              )
            })}
          </svg>
        )}
        {type === 'area' && (
          <svg className="w-full h-full" viewBox="0 0 100 100" preserveAspectRatio="none">
            <defs>
              <linearGradient id="areaGradient" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stopColor="#3b82f6" stopOpacity="0.3" />
                <stop offset="100%" stopColor="#3b82f6" stopOpacity="0" />
              </linearGradient>
            </defs>
            <path
              d={`${getLinePath()} L 100,100 L 0,100 Z`}
              fill="url(#areaGradient)"
            />
            <path
              d={getLinePath()}
              fill="none"
              stroke="#3b82f6"
              strokeWidth="0.5"
            />
          </svg>
        )}
      </div>
      <div className="mt-4 flex items-center justify-between text-sm">
        <span className="text-gray-500">Min: {minValue}</span>
        <span className="text-gray-500">Max: {maxValue}</span>
      </div>
    </div>
  )
}

interface MetricCardProps {
  title: string
  value: string | number
  change?: number
  trend?: 'up' | 'down'
  icon?: React.ReactNode
}

export function MetricCard({ title, value, change, trend, icon }: MetricCardProps) {
  return (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-gray-600">{title}</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">{value}</p>
          {change !== undefined && (
            <div className="flex items-center mt-2">
              {trend === 'up' ? (
                <TrendingUp className="w-4 h-4 text-green-500 mr-1" />
              ) : (
                <TrendingDown className="w-4 h-4 text-red-500 mr-1" />
              )}
              <span
                className={`text-sm font-medium ${
                  trend === 'up' ? 'text-green-600' : 'text-red-600'
                }`}
              >
                {Math.abs(change)}%
              </span>
              <span className="text-sm text-gray-500 ml-1">vs last period</span>
            </div>
          )}
        </div>
        {icon && <div className="text-primary-500">{icon}</div>}
      </div>
    </div>
  )
}
