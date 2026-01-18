import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { format } from 'date-fns'
import { 
  TableCellsIcon,
  ArrowDownTrayIcon,
  EyeIcon 
} from '@heroicons/react/24/outline'

import { datasetsApi } from '../api/client'

export default function DatasetsPage() {
  const { data: datasets, isLoading } = useQuery({
    queryKey: ['datasets'],
    queryFn: () => datasetsApi.list(),
  })

  const formatFileSize = (bytes: number) => {
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    if (bytes === 0) return '0 Bytes'
    const i = Math.floor(Math.log(bytes) / Math.log(1024))
    return Math.round(bytes / Math.pow(1024, i) * 100) / 100 + ' ' + sizes[i]
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-gov-blue"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gov-grey-900">Datasets</h1>
          <p className="text-gov-grey-600 mt-1">
            Browse and manage your processed datasets
          </p>
        </div>
        <Link to="/" className="btn btn-primary">
          Create New Dataset
        </Link>
      </div>

      {/* Datasets Grid */}
      {datasets && datasets.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {datasets.map((dataset) => (
            <div key={dataset.id} className="card hover:shadow-md transition-shadow">
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center">
                  <TableCellsIcon className="w-8 h-8 text-gov-blue mr-3" />
                  <div>
                    <h3 className="text-lg font-semibold text-gov-grey-900">
                      {dataset.name}
                    </h3>
                    <p className="text-sm text-gov-grey-500">
                      Version {dataset.version}
                    </p>
                  </div>
                </div>
              </div>

              {/* Description */}
              {dataset.description && (
                <p className="text-sm text-gov-grey-600 mb-4 line-clamp-2">
                  {dataset.description}
                </p>
              )}

              {/* Stats */}
              <div className="grid grid-cols-2 gap-4 mb-4 text-sm">
                <div>
                  <span className="text-gov-grey-500">Rows:</span>
                  <span className="ml-2 font-medium">
                    {dataset.row_count.toLocaleString()}
                  </span>
                </div>
                <div>
                  <span className="text-gov-grey-500">Columns:</span>
                  <span className="ml-2 font-medium">{dataset.column_count}</span>
                </div>
                <div>
                  <span className="text-gov-grey-500">Size:</span>
                  <span className="ml-2 font-medium">
                    {formatFileSize(dataset.file_size_bytes)}
                  </span>
                </div>
                <div>
                  <span className="text-gov-grey-500">Format:</span>
                  <span className="ml-2 font-medium uppercase">
                    {dataset.format}
                  </span>
                </div>
              </div>

              {/* Licence */}
              {dataset.licence && (
                <div className="mb-4">
                  <span className="badge badge-info">{dataset.licence}</span>
                </div>
              )}

              {/* Created date */}
              <p className="text-xs text-gov-grey-500 mb-4">
                Created {format(new Date(dataset.created_at), 'PPp')}
              </p>

              {/* Actions */}
              <div className="flex space-x-2">
                <Link
                  to={`/datasets/${dataset.id}`}
                  className="btn btn-primary flex-1 text-sm"
                >
                  <EyeIcon className="w-4 h-4 mr-1" />
                  View
                </Link>
                <button
                  onClick={() => {
                    // TODO: Implement download
                    console.log('Download dataset:', dataset.id)
                  }}
                  className="btn btn-secondary text-sm"
                >
                  <ArrowDownTrayIcon className="w-4 h-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-12">
          <TableCellsIcon className="w-16 h-16 text-gov-grey-300 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gov-grey-900 mb-2">
            No datasets yet
          </h3>
          <p className="text-gov-grey-600 mb-6">
            Create your first dataset by ingesting data from a URL
          </p>
          <Link to="/" className="btn btn-primary">
            Get Started
          </Link>
        </div>
      )}
    </div>
  )
}