import { useState } from 'react'
import { 
  ArrowDownTrayIcon,
  InformationCircleIcon 
} from '@heroicons/react/24/outline'
import type { DatasetPreview } from '../types'

interface DataPreviewProps {
  preview: DatasetPreview
  onDownload?: (format: 'csv' | 'parquet') => void
}

export default function DataPreview({ preview, onDownload }: DataPreviewProps) {
  const [currentPage, setCurrentPage] = useState(0)
  const rowsPerPage = 10
  
  const totalPages = Math.ceil(preview.rows.length / rowsPerPage)
  const startIndex = currentPage * rowsPerPage
  const endIndex = startIndex + rowsPerPage
  const currentRows = preview.rows.slice(startIndex, endIndex)

  return (
    <div className="space-y-4">
      {/* Schema Info */}
      <div className="bg-gov-grey-50 p-4 rounded-lg">
        <h3 className="text-sm font-medium text-gov-grey-900 mb-2">Schema</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {preview.schema.columns.map((column) => (
            <div key={column.name} className="text-sm">
              <span className="font-medium">{column.name}</span>
              <span className="text-gov-grey-500 ml-2">({column.type})</span>
              {!column.nullable && (
                <span className="text-red-500 ml-1">*</span>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Stats */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-6 text-sm text-gov-grey-600">
          <span>{preview.total_rows.toLocaleString()} total rows</span>
          <span>{preview.schema.columns.length} columns</span>
          <span>Showing {startIndex + 1}-{Math.min(endIndex, preview.rows.length)}</span>
        </div>
        
        {onDownload && (
          <div className="flex space-x-2">
            <button
              onClick={() => onDownload('csv')}
              className="btn btn-secondary text-sm"
            >
              <ArrowDownTrayIcon className="w-4 h-4 mr-1" />
              CSV
            </button>
            <button
              onClick={() => onDownload('parquet')}
              className="btn btn-secondary text-sm"
            >
              <ArrowDownTrayIcon className="w-4 h-4 mr-1" />
              Parquet
            </button>
          </div>
        )}
      </div>

      {/* Issues */}
      {preview.issues.length > 0 && (
        <div className="bg-yellow-50 border border-yellow-200 rounded-md p-4">
          <div className="flex">
            <InformationCircleIcon className="w-5 h-5 text-yellow-400 mt-0.5" />
            <div className="ml-3">
              <h3 className="text-sm font-medium text-yellow-800">Data Quality Issues</h3>
              <ul className="text-sm text-yellow-700 mt-1 list-disc list-inside">
                {preview.issues.map((issue, index) => (
                  <li key={index}>{issue}</li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Data Table */}
      <div className="overflow-x-auto border border-gov-grey-200 rounded-lg">
        <table className="min-w-full divide-y divide-gov-grey-200">
          <thead className="bg-gov-grey-50">
            <tr>
              {preview.schema.columns.map((column) => (
                <th
                  key={column.name}
                  className="px-6 py-3 text-left text-xs font-medium text-gov-grey-500 uppercase tracking-wider"
                >
                  {column.name}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gov-grey-200">
            {currentRows.map((row, index) => (
              <tr key={startIndex + index} className="hover:bg-gov-grey-50">
                {preview.schema.columns.map((column) => (
                  <td
                    key={column.name}
                    className="px-6 py-4 whitespace-nowrap text-sm text-gov-grey-900"
                  >
                    {row[column.name] !== null && row[column.name] !== undefined
                      ? String(row[column.name])
                      : <span className="text-gov-grey-400 italic">null</span>
                    }
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-between">
          <button
            onClick={() => setCurrentPage(Math.max(0, currentPage - 1))}
            disabled={currentPage === 0}
            className="btn btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Previous
          </button>
          
          <span className="text-sm text-gov-grey-600">
            Page {currentPage + 1} of {totalPages}
          </span>
          
          <button
            onClick={() => setCurrentPage(Math.min(totalPages - 1, currentPage + 1))}
            disabled={currentPage === totalPages - 1}
            className="btn btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Next
          </button>
        </div>
      )}
    </div>
  )
}