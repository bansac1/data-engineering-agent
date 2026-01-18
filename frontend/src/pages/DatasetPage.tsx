import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { format } from 'date-fns'
import toast from 'react-hot-toast'
import { 
  ArrowDownTrayIcon,
  InformationCircleIcon,
  TableCellsIcon 
} from '@heroicons/react/24/outline'

import { datasetsApi } from '../api/client'
import DataPreview from '../components/DataPreview'

export default function DatasetPage() {
  const { datasetId } = useParams<{ datasetId: string }>()

  const { data: dataset, isLoading } = useQuery({
    queryKey: ['dataset', datasetId],
    queryFn: () => datasetsApi.get(datasetId!),
    enabled: !!datasetId,
  })

  const { data: sample } = useQuery({
    queryKey: ['dataset-sample', datasetId],
    queryFn: () => datasetsApi.getSample(datasetId!),
    enabled: !!datasetId,
  })

  const handleDownload = async (format: 'csv' | 'parquet') => {
    if (!datasetId) return

    try {
      const blob = await datasetsApi.download(datasetId, format)
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${dataset?.name || 'dataset'}.${format}`
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
      toast.success(`Downloaded ${format.toUpperCase()} file`)
    } catch (error) {
      toast.error('Failed to download file')
    }
  }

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

  if (!dataset) {
    return (
      <div className="text-center py-12">
        <h1 className="text-2xl font-bold text-gov-grey-900 mb-4">
          Dataset not found
        </h1>
        <p className="text-gov-grey-600">
          The dataset you're looking for doesn't exist or has been removed.
        </p>
      </div>
    )
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="card">
        <div className="flex items-start justify-between">
          <div className="flex items-start space-x-4">
            <TableCellsIcon className="w-8 h-8 text-gov-blue mt-1" />
            <div>
              <h1 className="text-3xl font-bold text-gov-grey-900">
                {dataset.name}
              </h1>
              {dataset.description && (
                <p className="text-gov-grey-600 mt-2">{dataset.description}</p>
              )}
              <div className="flex items-center space-x-4 mt-4">
                <span className="badge badge-info">
                  Version {dataset.version}
                </span>
                <span className="badge badge-info uppercase">
                  {dataset.format}
                </span>
                {dataset.licence && (
                  <span className="badge badge-success">{dataset.licence}</span>
                )}
              </div>
            </div>
          </div>
          
          <div className="flex space-x-3">
            <button
              onClick={() => handleDownload('csv')}
              className="btn btn-secondary"
            >
              <ArrowDownTrayIcon className="w-4 h-4 mr-2" />
              Download CSV
            </button>
            <button
              onClick={() => handleDownload('parquet')}
              className="btn btn-primary"
            >
              <ArrowDownTrayIcon className="w-4 h-4 mr-2" />
              Download Parquet
            </button>
          </div>
        </div>
      </div>

      {/* Metadata */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="card">
          <h3 className="text-sm font-medium text-gov-grey-500 mb-2">Rows</h3>
          <p className="text-2xl font-bold text-gov-grey-900">
            {dataset.row_count.toLocaleString()}
          </p>
        </div>
        
        <div className="card">
          <h3 className="text-sm font-medium text-gov-grey-500 mb-2">Columns</h3>
          <p className="text-2xl font-bold text-gov-grey-900">
            {dataset.column_count}
          </p>
        </div>
        
        <div className="card">
          <h3 className="text-sm font-medium text-gov-grey-500 mb-2">File Size</h3>
          <p className="text-2xl font-bold text-gov-grey-900">
            {formatFileSize(dataset.file_size_bytes)}
          </p>
        </div>
        
        <div className="card">
          <h3 className="text-sm font-medium text-gov-grey-500 mb-2">Created</h3>
          <p className="text-lg font-semibold text-gov-grey-900">
            {format(new Date(dataset.created_at), 'PPp')}
          </p>
        </div>
      </div>

      {/* Source Information */}
      {dataset.source_url && (
        <div className="card">
          <h2 className="text-xl font-semibold mb-4">Source Information</h2>
          <div className="bg-gov-grey-50 p-4 rounded-lg">
            <div className="flex items-start space-x-3">
              <InformationCircleIcon className="w-5 h-5 text-gov-blue mt-0.5" />
              <div>
                <p className="text-sm font-medium text-gov-grey-900 mb-1">
                  Original Source URL
                </p>
                <a
                  href={dataset.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-sm text-gov-blue hover:underline break-all"
                >
                  {dataset.source_url}
                </a>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Schema */}
      <div className="card">
        <h2 className="text-xl font-semibold mb-4">Schema</h2>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gov-grey-200">
            <thead className="bg-gov-grey-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gov-grey-500 uppercase tracking-wider">
                  Column Name
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gov-grey-500 uppercase tracking-wider">
                  Data Type
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gov-grey-500 uppercase tracking-wider">
                  Nullable
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gov-grey-500 uppercase tracking-wider">
                  Description
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gov-grey-200">
              {dataset.schema_json.columns?.map((column: any, index: number) => (
                <tr key={index} className="hover:bg-gov-grey-50">
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gov-grey-900">
                    {column.name}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gov-grey-500">
                    <span className="badge badge-info">{column.type}</span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gov-grey-500">
                    {column.nullable ? 'Yes' : 'No'}
                  </td>
                  <td className="px-6 py-4 text-sm text-gov-grey-500">
                    {column.description || '-'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Data Preview */}
      {sample && (
        <div className="card">
          <h2 className="text-xl font-semibold mb-4">Data Preview</h2>
          <DataPreview preview={sample} onDownload={handleDownload} />
        </div>
      )}
    </div>
  )
}