import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { motion } from 'framer-motion'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { 
  Upload as UploadIcon, 
  FileText, 
  CheckCircle, 
  AlertCircle,
  X,
  Download,
  Eye
} from 'lucide-react'
import { formatFileSize } from '@/utils/format'
import toast from 'react-hot-toast'

interface UploadedFile {
  id: string
  file: File
  status: 'pending' | 'processing' | 'completed' | 'error'
  progress: number
  preview?: any[]
  errors?: string[]
}

export const Upload = () => {
  const [uploadedFiles, setUploadedFiles] = useState<UploadedFile[]>([])
  const [isUploading, setIsUploading] = useState(false)

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const newFiles: UploadedFile[] = acceptedFiles.map(file => ({
      id: Math.random().toString(36).substr(2, 9),
      file,
      status: 'pending',
      progress: 0
    }))

    setUploadedFiles(prev => [...prev, ...newFiles])
    toast.success(`${acceptedFiles.length} file(s) added`)
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'text/csv': ['.csv'],
      'application/vnd.ms-excel': ['.xls'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx']
    },
    maxSize: 10 * 1024 * 1024, // 10MB
    multiple: true
  })

  const removeFile = (fileId: string) => {
    setUploadedFiles(prev => prev.filter(f => f.id !== fileId))
    toast.success('File removed')
  }

  const processFile = async (fileId: string) => {
    setUploadedFiles(prev => prev.map(f => 
      f.id === fileId ? { ...f, status: 'processing' as const } : f
    ))

    // Simulate file processing
    for (let progress = 0; progress <= 100; progress += 10) {
      await new Promise(resolve => setTimeout(resolve, 200))
      setUploadedFiles(prev => prev.map(f => 
        f.id === fileId ? { ...f, progress } : f
      ))
    }

    // Mock validation results
    const mockPreview = [
      { name: 'Dr. John Smith', npi: '1234567890', specialty: 'Cardiology', city: 'New York' },
      { name: 'Dr. Jane Doe', npi: '0987654321', specialty: 'Dermatology', city: 'Los Angeles' },
      { name: 'Dr. Mike Johnson', npi: '1122334455', specialty: 'Neurology', city: 'Chicago' }
    ]

    setUploadedFiles(prev => prev.map(f => 
      f.id === fileId 
        ? { 
            ...f, 
            status: 'completed' as const, 
            progress: 100,
            preview: mockPreview
          } 
        : f
    ))

    toast.success('File processed successfully')
  }

  const uploadAllFiles = async () => {
    setIsUploading(true)
    
    // Process all pending files
    for (const file of uploadedFiles.filter(f => f.status === 'pending')) {
      await processFile(file.id)
    }

    setIsUploading(false)
    toast.success('All files processed successfully')
  }

  const downloadTemplate = () => {
    // Create a simple CSV template
    const csvContent = "name,npi,specialty,city,state,phone,email\nDr. John Smith,1234567890,Cardiology,New York,NY,555-123-4567,john@example.com"
    const blob = new Blob([csvContent], { type: 'text/csv' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'provider_template.csv'
    a.click()
    window.URL.revokeObjectURL(url)
  }

  const getStatusIcon = (status: UploadedFile['status']) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-success-500" />
      case 'processing':
        return <div className="w-5 h-5 border-2 border-medical-500 border-t-transparent rounded-full animate-spin" />
      case 'error':
        return <AlertCircle className="w-5 h-5 text-error-500" />
      default:
        return <FileText className="w-5 h-5 text-gray-400" />
    }
  }

  const getStatusColor = (status: UploadedFile['status']) => {
    switch (status) {
      case 'completed':
        return 'border-success-200 bg-success-50'
      case 'processing':
        return 'border-medical-200 bg-medical-50'
      case 'error':
        return 'border-error-200 bg-error-50'
      default:
        return 'border-gray-200 bg-white'
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Upload Data</h1>
          <p className="text-gray-600 mt-1">
            Upload provider datasets for validation
          </p>
        </div>
        <div className="flex items-center space-x-3">
          <Button variant="outline" onClick={downloadTemplate}>
            <Download className="w-4 h-4 mr-2" />
            Download Template
          </Button>
        </div>
      </div>

      {/* Upload Area */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
      >
        <Card>
          <CardHeader>
            <CardTitle className="text-lg font-semibold">Upload Files</CardTitle>
          </CardHeader>
          <CardContent>
            <div
              {...getRootProps()}
              className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
                isDragActive
                  ? 'border-medical-500 bg-medical-50'
                  : 'border-gray-300 hover:border-medical-400 hover:bg-gray-50'
              }`}
            >
              <input {...getInputProps()} />
              <UploadIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <p className="text-lg font-medium text-gray-900 mb-2">
                {isDragActive ? 'Drop files here' : 'Drag & drop files here'}
              </p>
              <p className="text-gray-500 mb-4">
                or click to select files
              </p>
              <div className="flex items-center justify-center space-x-4 text-sm text-gray-500">
                <span>CSV, XLS, XLSX</span>
                <span>•</span>
                <span>Max 10MB per file</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </motion.div>

      {/* File List */}
      {uploadedFiles.length > 0 && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3, delay: 0.1 }}
        >
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle className="text-lg font-semibold">
                  Uploaded Files ({uploadedFiles.length})
                </CardTitle>
                {uploadedFiles.some(f => f.status === 'pending') && (
                  <Button 
                    onClick={uploadAllFiles}
                    disabled={isUploading}
                    className="bg-medical-500 hover:bg-medical-600 text-white"
                  >
                    {isUploading ? 'Processing...' : 'Process All Files'}
                  </Button>
                )}
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {uploadedFiles.map((file) => (
                  <motion.div
                    key={file.id}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ duration: 0.3 }}
                    className={`p-4 rounded-lg border ${getStatusColor(file.status)}`}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-3">
                        {getStatusIcon(file.status)}
                        <div>
                          <p className="font-medium text-gray-900">{file.file.name}</p>
                          <p className="text-sm text-gray-500">
                            {formatFileSize(file.file.size)} • {file.file.type}
                          </p>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        {file.status === 'pending' && (
                          <Button
                            size="sm"
                            onClick={() => processFile(file.id)}
                            className="bg-medical-500 hover:bg-medical-600 text-white"
                          >
                            Process
                          </Button>
                        )}
                        {file.status === 'completed' && (
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => {/* Show preview */}}
                          >
                            <Eye className="w-4 h-4 mr-1" />
                            Preview
                          </Button>
                        )}
                        <Button
                          size="sm"
                          variant="ghost"
                          onClick={() => removeFile(file.id)}
                          className="text-gray-400 hover:text-gray-600"
                        >
                          <X className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>

                    {file.status === 'processing' && (
                      <div className="mt-3">
                        <div className="flex justify-between text-sm text-gray-600 mb-1">
                          <span>Processing...</span>
                          <span>{file.progress}%</span>
                        </div>
                        <div className="w-full bg-gray-200 rounded-full h-2">
                          <div 
                            className="bg-medical-500 h-2 rounded-full transition-all duration-300"
                            style={{ width: `${file.progress}%` }}
                          />
                        </div>
                      </div>
                    )}

                    {file.status === 'completed' && file.preview && (
                      <div className="mt-3">
                        <p className="text-sm font-medium text-gray-700 mb-2">
                          Preview ({file.preview.length} rows):
                        </p>
                        <div className="bg-white rounded border overflow-hidden">
                          <table className="w-full text-sm">
                            <thead className="bg-gray-50">
                              <tr>
                                <th className="px-3 py-2 text-left">Name</th>
                                <th className="px-3 py-2 text-left">NPI</th>
                                <th className="px-3 py-2 text-left">Specialty</th>
                                <th className="px-3 py-2 text-left">City</th>
                              </tr>
                            </thead>
                            <tbody>
                              {file.preview.slice(0, 3).map((row, index) => (
                                <tr key={index} className="border-t">
                                  <td className="px-3 py-2">{row.name}</td>
                                  <td className="px-3 py-2">{row.npi}</td>
                                  <td className="px-3 py-2">{row.specialty}</td>
                                  <td className="px-3 py-2">{row.city}</td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      </div>
                    )}
                  </motion.div>
                ))}
              </div>
            </CardContent>
          </Card>
        </motion.div>
      )}

      {/* Instructions */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.2 }}
      >
        <Card>
          <CardHeader>
            <CardTitle className="text-lg font-semibold">File Format Requirements</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h4 className="font-medium text-gray-900 mb-2">Required Columns</h4>
                <ul className="space-y-1 text-sm text-gray-600">
                  <li>• Name (Provider full name)</li>
                  <li>• NPI (National Provider Identifier)</li>
                  <li>• Specialty (Medical specialty)</li>
                  <li>• City (Provider city)</li>
                  <li>• State (Provider state)</li>
                </ul>
              </div>
              <div>
                <h4 className="font-medium text-gray-900 mb-2">Optional Columns</h4>
                <ul className="space-y-1 text-sm text-gray-600">
                  <li>• Phone (Contact number)</li>
                  <li>• Email (Email address)</li>
                  <li>• Website (Provider website)</li>
                  <li>• Address (Full address)</li>
                  <li>• Zip (ZIP code)</li>
                </ul>
              </div>
            </div>
          </CardContent>
        </Card>
      </motion.div>
    </div>
  )
}
