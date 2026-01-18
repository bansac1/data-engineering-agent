import { format } from 'date-fns'
import { 
  CheckCircleIcon, 
  XCircleIcon, 
  ClockIcon,
  PlayIcon 
} from '@heroicons/react/24/outline'
import type { JobStep } from '../types'

interface JobStepsProps {
  steps: JobStep[]
}

export default function JobSteps({ steps }: JobStepsProps) {
  const getStepIcon = (status: JobStep['status']) => {
    switch (status) {
      case 'completed':
        return <CheckCircleIcon className="w-5 h-5 text-green-600" />
      case 'failed':
        return <XCircleIcon className="w-5 h-5 text-red-600" />
      case 'running':
        return <PlayIcon className="w-5 h-5 text-blue-600" />
      default:
        return <ClockIcon className="w-5 h-5 text-gov-grey-400" />
    }
  }

  const getStepStatusClass = (status: JobStep['status']) => {
    switch (status) {
      case 'completed':
        return 'border-green-200 bg-green-50'
      case 'failed':
        return 'border-red-200 bg-red-50'
      case 'running':
        return 'border-blue-200 bg-blue-50'
      default:
        return 'border-gov-grey-200 bg-gov-grey-50'
    }
  }

  if (steps.length === 0) {
    return (
      <div className="card">
        <h2 className="text-xl font-semibold mb-4">Execution Steps</h2>
        <p className="text-gov-grey-600">No execution steps available yet.</p>
      </div>
    )
  }

  return (
    <div className="card">
      <h2 className="text-xl font-semibold mb-6">Execution Steps</h2>
      
      <div className="space-y-4">
        {steps.map((step, index) => (
          <div
            key={index}
            className={`border rounded-lg p-4 ${getStepStatusClass(step.status)}`}
          >
            <div className="flex items-start space-x-3">
              {getStepIcon(step.status)}
              
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between">
                  <h3 className="text-sm font-medium text-gov-grey-900">
                    {step.tool.charAt(0).toUpperCase() + step.tool.slice(1)}
                  </h3>
                  <span className="text-xs text-gov-grey-500">
                    Step {index + 1}
                  </span>
                </div>
                
                {/* Step arguments */}
                {Object.keys(step.args).length > 0 && (
                  <div className="mt-2">
                    <details className="text-sm">
                      <summary className="cursor-pointer text-gov-grey-600 hover:text-gov-grey-900">
                        Arguments
                      </summary>
                      <pre className="mt-2 text-xs bg-white p-2 rounded border overflow-x-auto">
                        {JSON.stringify(step.args, null, 2)}
                      </pre>
                    </details>
                  </div>
                )}
                
                {/* Timestamps */}
                <div className="mt-2 flex items-center space-x-4 text-xs text-gov-grey-500">
                  {step.started_at && (
                    <span>Started: {format(new Date(step.started_at), 'HH:mm:ss')}</span>
                  )}
                  {step.completed_at && (
                    <span>Completed: {format(new Date(step.completed_at), 'HH:mm:ss')}</span>
                  )}
                  {step.started_at && step.completed_at && (
                    <span>
                      Duration: {Math.round(
                        (new Date(step.completed_at).getTime() - new Date(step.started_at).getTime()) / 1000
                      )}s
                    </span>
                  )}
                </div>
                
                {/* Error message */}
                {step.error && (
                  <div className="mt-3 p-3 bg-red-100 border border-red-200 rounded text-sm">
                    <p className="font-medium text-red-800">Error:</p>
                    <p className="text-red-700 mt-1">{step.error}</p>
                  </div>
                )}
                
                {/* Result preview */}
                {step.result && step.status === 'completed' && (
                  <div className="mt-3">
                    <details className="text-sm">
                      <summary className="cursor-pointer text-gov-grey-600 hover:text-gov-grey-900">
                        Result
                      </summary>
                      <pre className="mt-2 text-xs bg-white p-2 rounded border overflow-x-auto max-h-32">
                        {JSON.stringify(step.result, null, 2)}
                      </pre>
                    </details>
                  </div>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}