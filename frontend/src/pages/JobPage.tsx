import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { format } from 'date-fns'
import { 
  CheckCircleIcon, 
  XCircleIcon, 
  ClockIcon,
  ExclamationTriangleIcon,
  ArrowDownTrayIcon,
  DocumentTextIcon,
  TableCellsIcon 
} from '@heroicons/react/24/outline'

import { jobsApi, createJobWebSocket } from '../api/client'
import type { Job } from '../types'
import DataPreview from '../components/DataPreview'
import JobSteps from '../components/JobSteps'
import ChatPanel from '../components/ChatPanel'

export default function JobPage() {
  const { jobId } = useParams<{ jobId: string }>()
  const [wsUpdates, setWsUpdates] = useState<any[]>([])

  const { data: job, refetch } = useQuery({
    queryKey: ['job', jobId],
    queryFn: () => jobsApi.get(jobId!),
    enabled: !!jobId,
    refetchInterval: (data) => {
      // Stop polling when job is complete
      return data?.status === 'running' ? 2000 : false
    }
  })

  const { data: preview } = useQuery({
    queryKey: ['job-preview', jobId],
    queryFn: () => jobsApi.getPreview(jobId!),
    enabled: !!jobId && job?.status === 'succeeded',
  })

  // WebSocket connection for real-time updates
  useEffect(() => {
    if (!jobId) return

    const ws = createJobWebSocket(jobId, (data) => {
      setWsUpdates(prev => [...prev, data])
      // Refetch job data when we get updates
      refetch()
    })

    return () => {
      ws.close()
    }
  }, [jobId, refetch])

  if (!job) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-gov-blue"></div>
      </div>
    )
  }

  const getStatusIcon = (status: Job['status']) => {
    switch (status) {
      case 'succeeded':
        return <CheckCircleIcon className="w-6 h-6 text-green-600" />
      case 'failed':
        return <XCircleIcon className="w-6 h-6 text-red-600" />
      case 'running':
        return <ClockIcon className="w-6 h-6 text-blue-600 animate-spin" />
      case 'needs_user_input':
        return <ExclamationTriangleIcon className="w-6 h-6 text-yellow-600" />
      default:
        return <ClockIcon className="w-6 h-6 text-gov-grey-400" />
    }
  }

  const getStatusBadge = (status: Job['status']) => {
    const baseClasses = "badge"
    switch (status) {
      case 'succeeded':
        return `${baseClasses} badge-success`
      case 'failed':
        return `${baseClasses} badge-error`
      case 'running':
        return `${baseClasses} badge-info`
      case 'needs_user_input':
        return `${baseClasses} badge-warning`
      default:
        return `${baseClasses} bg-gov-grey-100 text-gov-grey-800`
    }
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="card">
        <div className="flex items-start justify-between">
          <div className="flex items-start space-x-4">
            {getStatusIcon(job.status)}
            <div>
              <h1 className="text-2xl font-bold text-gov-grey-900">
                {job.dataset_name || `Job ${job.id.slice(0, 8)}`}
              </h1>
              <p className="text-gov-grey-600 mt-1">{job.user_prompt}</p>
              <div className="flex items-center space-x-4 mt-3">
                <span className={getStatusBadge(job.status)}>
                  {job.status.replace('_', ' ').toUpperCase()}
                </span>
                <span className="text-sm text-gov-grey-500">
                  Created {format(new Date(job.created_at), 'PPp')}
                </span>
              </div>
            </div>
          </div>
          
          {/* Action buttons */}
          <div className="flex space-x-3">
            {job.dataset_id && (
              <Link
                to={`/datasets/${job.dataset_id}`}
                className="btn btn-secondary"
              >
                <TableCellsIcon className="w-4 h-4 mr-2" />
                View Dataset
              </Link>
            )}
            {job.recipe_id && (
              <Link
                to={`/recipes/${job.recipe_id}`}
                className="btn btn-secondary"
              >
                <DocumentTextIcon className="w-4 h-4 mr-2" />
                View Recipe
              </Link>
            )}
          </div>
        </div>

        {/* Progress bar */}
        {job.status === 'running' && (
          <div className="mt-6">
            <div className="flex justify-between text-sm text-gov-grey-600 mb-2">
              <span>Progress</span>
              <span>{Math.round(job.progress_percent)}%</span>
            </div>
            <div className="w-full bg-gov-grey-200 rounded-full h-2">
              <div
                className="bg-gov-blue h-2 rounded-full transition-all duration-300"
                style={{ width: `${job.progress_percent}%` }}
              />
            </div>
            {job.current_step && (
              <p className="text-sm text-gov-grey-600 mt-2">
                Current step: {job.current_step}
              </p>
            )}
          </div>
        )}

        {/* Error message */}
        {job.error_message && (
          <div className="mt-6 p-4 bg-red-50 border border-red-200 rounded-md">
            <div className="flex">
              <XCircleIcon className="w-5 h-5 text-red-400 mt-0.5" />
              <div className="ml-3">
                <h3 className="text-sm font-medium text-red-800">Error</h3>
                <p className="text-sm text-red-700 mt-1">{job.error_message}</p>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Job Steps */}
      <JobSteps steps={job.steps} />

      {/* Data Preview */}
      {preview && (
        <div className="card">
          <h2 className="text-xl font-semibold mb-4">Data Preview</h2>
          <DataPreview preview={preview} />
        </div>
      )}

      {/* Chat Panel for iteration */}
      {(job.status === 'succeeded' || job.status === 'needs_user_input') && (
        <ChatPanel jobId={job.id} />
      )}

      {/* WebSocket Updates (for debugging) */}
      {wsUpdates.length > 0 && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Live Updates</h3>
          <div className="space-y-2 max-h-64 overflow-y-auto">
            {wsUpdates.map((update, index) => (
              <div key={index} className="text-sm bg-gov-grey-50 p-2 rounded">
                <pre>{JSON.stringify(update, null, 2)}</pre>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}