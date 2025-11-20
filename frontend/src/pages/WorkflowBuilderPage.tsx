import { WorkflowBuilder } from '../components/WorkflowBuilder'

export function WorkflowBuilderPage() {
  return (
    <div className="h-screen flex flex-col">
      <div className="p-6 border-b border-gray-200 bg-white">
        <h1 className="text-2xl font-bold text-gray-900">Workflow Builder</h1>
        <p className="text-gray-600 mt-1">Drag and drop to build your workflow</p>
      </div>
      <div className="flex-1 overflow-hidden">
        <WorkflowBuilder />
      </div>
    </div>
  )
}

