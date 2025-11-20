import { useState } from 'react'
import { Plus, Trash2, Move, Settings, Save, Play, Copy, ArrowRight } from 'lucide-react'
import apiClient from '../api/client'

interface WorkflowStep {
  id: string
  type: string
  name: string
  config: any
}

export function WorkflowBuilder() {
  const [steps, setSteps] = useState<WorkflowStep[]>([])
  const [selectedStep, setSelectedStep] = useState<string | null>(null)
  const [draggedStep, setDraggedStep] = useState<string | null>(null)
  const [workflowName, setWorkflowName] = useState('Untitled Workflow')

  const addStep = (type: string) => {
    const newStep: WorkflowStep = {
      id: `step_${Date.now()}`,
      type,
      name: `${type.charAt(0).toUpperCase() + type.slice(1)} Step`,
      config: {}
    }
    setSteps([...steps, newStep])
    setSelectedStep(newStep.id)
  }

  const deleteStep = (id: string) => {
    setSteps(steps.filter(s => s.id !== id))
    if (selectedStep === id) {
      setSelectedStep(null)
    }
  }

  const updateStepName = (id: string, name: string) => {
    setSteps(steps.map(s => s.id === id ? { ...s, name } : s))
  }

  const duplicateStep = (id: string) => {
    const step = steps.find(s => s.id === id)
    if (step) {
      const newStep: WorkflowStep = {
        ...step,
        id: `step_${Date.now()}`,
        name: `${step.name} (Copy)`
      }
      const index = steps.findIndex(s => s.id === id)
      const newSteps = [...steps]
      newSteps.splice(index + 1, 0, newStep)
      setSteps(newSteps)
    }
  }

  const moveStep = (fromIndex: number, toIndex: number) => {
    const newSteps = [...steps]
    const [removed] = newSteps.splice(fromIndex, 1)
    newSteps.splice(toIndex, 0, removed)
    setSteps(newSteps)
  }

  const handleDragStart = (id: string) => {
    setDraggedStep(id)
  }

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
  }

  const handleDrop = (targetIndex: number) => {
    if (draggedStep === null) return
    const draggedIndex = steps.findIndex(s => s.id === draggedStep)
    if (draggedIndex !== -1 && draggedIndex !== targetIndex) {
      moveStep(draggedIndex, targetIndex)
    }
    setDraggedStep(null)
  }

  const saveWorkflow = async () => {
    try {
      const workflowData = {
        name: workflowName,
        description: '',
        steps: steps.map(step => ({
          id: step.id,
          type: step.type,
          name: step.name,
          config: step.config
        })),
        variables: {},
        conditions: []
      }
      
      // Check if we're updating an existing workflow
      const workflowId = (window as any).currentWorkflowId
      if (workflowId) {
        await apiClient.put(`/workflows/${workflowId}`, workflowData)
      } else {
        await apiClient.post('/workflows', workflowData)
      }
      
      alert('Workflow saved successfully!')
    } catch (error: any) {
      console.error('Failed to save workflow:', error)
      alert(`Failed to save workflow: ${error.response?.data?.detail || error.message}`)
    }
  }

  const runWorkflow = async () => {
    try {
      const workflowId = (window as any).currentWorkflowId
      if (!workflowId) {
        alert('Please save the workflow first before running it.')
        return
      }
      
      const response = await apiClient.post(`/workflows/${workflowId}/execute`, {})
      alert(`Workflow execution started! Execution ID: ${response.data.execution_id}`)
    } catch (error: any) {
      console.error('Failed to run workflow:', error)
      alert(`Failed to run workflow: ${error.response?.data?.detail || error.message}`)
    }
  }

  const stepTypes = [
    { id: 'llm', name: 'LLM', icon: '🤖', color: 'bg-blue-100 text-blue-800' },
    { id: 'integration', name: 'Integration', icon: '🔌', color: 'bg-green-100 text-green-800' },
    { id: 'condition', name: 'Condition', icon: '❓', color: 'bg-yellow-100 text-yellow-800' },
    { id: 'transform', name: 'Transform', icon: '🔄', color: 'bg-purple-100 text-purple-800' },
  ]

  return (
    <div className="flex h-full flex-col">
      {/* Toolbar */}
      <div className="bg-white border-b border-gray-200 px-4 py-2 flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <input
            type="text"
            value={workflowName}
            onChange={(e) => setWorkflowName(e.target.value)}
            className="text-lg font-semibold bg-transparent border-none focus:outline-none focus:ring-2 focus:ring-primary-500 rounded px-2"
            placeholder="Workflow Name"
          />
        </div>
        <div className="flex items-center space-x-2">
          <button
            onClick={runWorkflow}
            className="flex items-center space-x-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
          >
            <Play className="w-4 h-4" />
            <span>Run</span>
          </button>
          <button
            onClick={saveWorkflow}
            className="flex items-center space-x-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors"
          >
            <Save className="w-4 h-4" />
            <span>Save</span>
          </button>
        </div>
      </div>

      <div className="flex flex-1 overflow-hidden">
        {/* Sidebar - Step Types */}
        <div className="w-64 bg-gray-50 border-r border-gray-200 p-4 overflow-y-auto">
          <h3 className="font-semibold text-gray-900 mb-4">Add Step</h3>
          <div className="space-y-2">
            {stepTypes.map(type => (
              <button
                key={type.id}
                onClick={() => addStep(type.id)}
                className={`w-full flex items-center space-x-2 px-3 py-2 rounded-lg border border-gray-200 hover:bg-white transition-colors ${type.color}`}
              >
                <span className="text-xl">{type.icon}</span>
                <span className="font-medium">{type.name}</span>
              </button>
            ))}
          </div>
        </div>

        {/* Main Canvas */}
        <div className="flex-1 p-6 overflow-auto bg-gray-50">
          <div className="max-w-4xl mx-auto">
            {steps.length === 0 ? (
              <div className="text-center py-12">
                <p className="text-gray-500 mb-4">No steps yet. Add a step to get started.</p>
                <p className="text-sm text-gray-400">Drag and drop steps to reorder them</p>
              </div>
            ) : (
              <div className="space-y-4">
                {steps.map((step, index) => (
                  <div
                    key={step.id}
                    draggable
                    onDragStart={() => handleDragStart(step.id)}
                    onDragOver={handleDragOver}
                    onDrop={() => handleDrop(index)}
                    className={`bg-white rounded-lg shadow-sm p-4 border-2 cursor-move transition-all ${
                      selectedStep === step.id 
                        ? 'border-primary-500 shadow-md' 
                        : 'border-gray-200 hover:border-gray-300'
                    } ${draggedStep === step.id ? 'opacity-50' : ''}`}
                    onClick={() => setSelectedStep(step.id)}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-3 flex-1">
                        <div className="flex items-center space-x-2">
                          <Move className="w-4 h-4 text-gray-400" />
                          <div className="w-8 h-8 rounded-full bg-primary-100 text-primary-700 flex items-center justify-center font-semibold">
                            {index + 1}
                          </div>
                        </div>
                        <div className="flex-1">
                          <h3 className="font-semibold text-gray-900">{step.name}</h3>
                          <p className="text-sm text-gray-500 capitalize">{step.type}</p>
                        </div>
                        {index < steps.length - 1 && (
                          <ArrowRight className="w-5 h-5 text-gray-300" />
                        )}
                      </div>
                      <div className="flex items-center space-x-2">
                        <button
                          onClick={(e) => {
                            e.stopPropagation()
                            duplicateStep(step.id)
                          }}
                          className="p-2 hover:bg-gray-100 rounded transition-colors"
                          title="Duplicate step"
                        >
                          <Copy className="w-4 h-4 text-gray-600" />
                        </button>
                        <button
                          onClick={(e) => {
                            e.stopPropagation()
                            setSelectedStep(step.id)
                          }}
                          className="p-2 hover:bg-gray-100 rounded transition-colors"
                          title="Configure step"
                        >
                          <Settings className="w-4 h-4 text-gray-600" />
                        </button>
                        <button
                          onClick={(e) => {
                            e.stopPropagation()
                            deleteStep(step.id)
                          }}
                          className="p-2 hover:bg-red-100 rounded text-red-600 transition-colors"
                          title="Delete step"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Properties Panel */}
        {selectedStep && (
          <div className="w-80 bg-white border-l border-gray-200 p-4 overflow-y-auto">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-semibold text-gray-900">Step Properties</h3>
              <button
                onClick={() => setSelectedStep(null)}
                className="text-gray-400 hover:text-gray-600"
              >
                ×
              </button>
            </div>
            {(() => {
              const step = steps.find(s => s.id === selectedStep)
              if (!step) return null
              
              return (
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Step Name
                    </label>
                    <input
                      type="text"
                      value={step.name}
                      onChange={(e) => updateStepName(step.id, e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Type
                    </label>
                    <select 
                      value={step.type}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                      disabled
                    >
                      <option>{step.type}</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Configuration
                    </label>
                    <textarea
                      value={JSON.stringify(step.config, null, 2)}
                      onChange={(e) => {
                        try {
                          const config = JSON.parse(e.target.value)
                          setSteps(steps.map(s => s.id === step.id ? { ...s, config } : s))
                        } catch {
                          // Invalid JSON, ignore
                        }
                      }}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg font-mono text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
                      rows={8}
                      placeholder="{}"
                    />
                  </div>
                  <div className="pt-4 border-t border-gray-200">
                    <p className="text-xs text-gray-500">
                      Step ID: <code className="bg-gray-100 px-1 rounded">{step.id}</code>
                    </p>
                  </div>
                </div>
              )
            })()}
          </div>
        )}
      </div>
    </div>
  )
}

