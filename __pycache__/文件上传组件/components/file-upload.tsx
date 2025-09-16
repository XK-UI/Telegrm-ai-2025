"use client"

import type React from "react"
import { useState, useRef, useCallback } from "react"
import { Button } from "@/components/ui/button"
import { Progress } from "@/components/ui/progress"
import { X, Download, Upload, Plus } from "lucide-react"
import { cn } from "@/lib/utils"

interface FileItem {
  id: string
  file: File
  preview?: string
  progress: number
  status: "pending" | "uploading" | "success" | "error"
  error?: string
  url?: string
}

interface FileUploadProps {
  acceptedFileTypes?: string[]
  maxFileSize?: number
  multiple?: boolean
  uploadUrl?: string
  onFileListChange?: (files: FileItem[]) => void
  onUploadSuccess?: (file: FileItem) => void
  onUploadError?: (file: FileItem, error: string) => void
  className?: string
}

export function FileUpload({
  acceptedFileTypes = ["image/jpeg", "image/png", "image/jpg", "application/pdf"],
  maxFileSize = 100 * 1024 * 1024, // 100MB
  multiple = true,
  uploadUrl = "/api/upload",
  onFileListChange,
  onUploadSuccess,
  onUploadError,
  className,
}: FileUploadProps) {
  const [files, setFiles] = useState<FileItem[]>([])
  const [isDragOver, setIsDragOver] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const generatePreview = useCallback((file: File): Promise<string | undefined> => {
    return new Promise((resolve) => {
      if (file.type.startsWith("image/")) {
        const reader = new FileReader()
        reader.onload = (e) => resolve(e.target?.result as string)
        reader.onerror = () => resolve(undefined)
        reader.readAsDataURL(file)
      } else {
        resolve(undefined)
      }
    })
  }, [])

  const validateFile = useCallback(
    (file: File): { valid: boolean; error?: string } => {
      if (!acceptedFileTypes.includes(file.type)) {
        return { valid: false, error: `不支持的文件类型: ${file.type}` }
      }
      if (file.size > maxFileSize) {
        return { valid: false, error: `文件大小超过限制: ${(file.size / 1024 / 1024).toFixed(1)}MB` }
      }
      return { valid: true }
    },
    [acceptedFileTypes, maxFileSize],
  )

  const handleFiles = useCallback(
    async (selectedFiles: FileList) => {
      const newFiles: FileItem[] = []

      for (let i = 0; i < selectedFiles.length; i++) {
        const file = selectedFiles[i]
        const validation = validateFile(file)
        const preview = await generatePreview(file)

        const fileItem: FileItem = {
          id: `${Date.now()}-${i}`,
          file,
          preview,
          progress: 0,
          status: validation.valid ? "pending" : "error",
          error: validation.error,
        }

        newFiles.push(fileItem)
      }

      const updatedFiles = multiple ? [...files, ...newFiles] : newFiles
      setFiles(updatedFiles)
      onFileListChange?.(updatedFiles)

      newFiles.forEach((fileItem) => {
        if (fileItem.status === "pending") {
          uploadFile(fileItem)
        }
      })
    },
    [files, multiple, validateFile, generatePreview, onFileListChange],
  )

  const uploadFile = useCallback(
    async (fileItem: FileItem) => {
      const formData = new FormData()
      formData.append("files", fileItem.file)

      try {
        // Update status to uploading
        setFiles((prev) => prev.map((f) => (f.id === fileItem.id ? { ...f, status: "uploading" as const } : f)))

        const xhr = new XMLHttpRequest()

        // Track upload progress
        xhr.upload.addEventListener("progress", (e) => {
          if (e.lengthComputable) {
            const progress = Math.round((e.loaded / e.total) * 100)
            setFiles((prev) => prev.map((f) => (f.id === fileItem.id ? { ...f, progress } : f)))
          }
        })

        // Handle completion
        xhr.addEventListener("load", () => {
          if (xhr.status === 200) {
            try {
              const response = JSON.parse(xhr.responseText)
              const updatedFile = { ...fileItem, status: "success" as const, url: response.url, progress: 100 }
              setFiles((prev) => prev.map((f) => (f.id === fileItem.id ? updatedFile : f)))
              onUploadSuccess?.(updatedFile)
            } catch (error) {
              handleUploadError(fileItem, "响应解析失败")
            }
          } else {
            handleUploadError(fileItem, `上传失败: ${xhr.status}`)
          }
        })

        // Handle errors
        xhr.addEventListener("error", () => {
          handleUploadError(fileItem, "网络错误")
        })

        xhr.open("POST", uploadUrl)
        xhr.send(formData)
      } catch (error) {
        handleUploadError(fileItem, error instanceof Error ? error.message : "上传失败")
      }
    },
    [uploadUrl, onUploadSuccess],
  )

  const handleUploadError = useCallback(
    (fileItem: FileItem, error: string) => {
      const updatedFile = { ...fileItem, status: "error" as const, error, progress: 0 }
      setFiles((prev) => prev.map((f) => (f.id === fileItem.id ? updatedFile : f)))
      onUploadError?.(updatedFile, error)
    },
    [onUploadError],
  )

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(true)
  }, [])

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)
  }, [])

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault()
      setIsDragOver(false)

      const droppedFiles = e.dataTransfer.files
      if (droppedFiles.length > 0) {
        handleFiles(droppedFiles)
      }
    },
    [handleFiles],
  )

  const handleFileInputChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const selectedFiles = e.target.files
      if (selectedFiles && selectedFiles.length > 0) {
        handleFiles(selectedFiles)
      }
      // Reset input value to allow selecting the same file again
      e.target.value = ""
    },
    [handleFiles],
  )

  const removeFile = useCallback(
    (fileId: string) => {
      const updatedFiles = files.filter((f) => f.id !== fileId)
      setFiles(updatedFiles)
      onFileListChange?.(updatedFiles)
    },
    [files, onFileListChange],
  )

  const retryUpload = useCallback(
    (fileItem: FileItem) => {
      if (fileItem.status === "error") {
        uploadFile(fileItem)
      }
    },
    [uploadFile],
  )

  const downloadFile = useCallback((fileItem: FileItem) => {
    if (fileItem.url) {
      const link = document.createElement("a")
      link.href = fileItem.url
      link.download = fileItem.file.name
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
    }
  }, [])

  return (
    <div className={cn("w-full max-w-2xl mx-auto", className)}>
      <div
        className={cn(
          "border-2 border-dashed rounded-lg p-8 text-center transition-colors",
          "hover:border-gray-400 cursor-pointer",
          isDragOver ? "border-blue-400 bg-blue-50" : "border-gray-300 bg-gray-50",
        )}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        <div className="flex flex-col items-center gap-4">
          <div className="w-12 h-12 rounded-full bg-gray-100 flex items-center justify-center">
            <Plus className="w-6 h-6 text-gray-400" />
          </div>
          <div>
            <p className="text-sm font-medium text-gray-700 mb-1">点击或拖拽文件到此处上传</p>
            <p className="text-xs text-gray-500">
              Only pdf, png, jpg can be uploaded, and the size does not exceed 100MB
            </p>
          </div>
        </div>
      </div>

      <input
        ref={fileInputRef}
        type="file"
        multiple={multiple}
        accept={acceptedFileTypes.join(",")}
        onChange={handleFileInputChange}
        className="hidden"
      />

      {files.length > 0 && (
        <div className="mt-6 space-y-3">
          {files.map((fileItem) => (
            <div key={fileItem.id} className="flex items-center gap-3 p-3 bg-white border border-gray-200 rounded-lg">
              <div className="w-10 h-10 rounded bg-gray-100 flex items-center justify-center flex-shrink-0">
                {fileItem.preview ? (
                  <img
                    src={fileItem.preview || "/placeholder.svg"}
                    alt={fileItem.file.name}
                    className="w-full h-full object-cover rounded"
                  />
                ) : (
                  <div className="w-6 h-6 bg-gray-300 rounded" />
                )}
              </div>

              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-gray-900 truncate">{fileItem.file.name}</p>

                {fileItem.status === "uploading" && (
                  <div className="mt-1">
                    <Progress value={fileItem.progress} className="h-1" />
                  </div>
                )}

                {fileItem.status === "error" && <p className="text-xs text-red-500 mt-1">{fileItem.error}</p>}

                {fileItem.status === "success" && <p className="text-xs text-green-500 mt-1">上传成功</p>}
              </div>

              <div className="flex items-center gap-2">
                {fileItem.status === "success" && (
                  <Button variant="ghost" size="sm" onClick={() => downloadFile(fileItem)} className="h-8 w-8 p-0">
                    <Download className="w-4 h-4" />
                  </Button>
                )}

                {fileItem.status === "error" && (
                  <Button variant="ghost" size="sm" onClick={() => retryUpload(fileItem)} className="h-8 w-8 p-0">
                    <Upload className="w-4 h-4" />
                  </Button>
                )}

                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => removeFile(fileItem.id)}
                  className="h-8 w-8 p-0 text-gray-400 hover:text-red-500"
                >
                  <X className="w-4 h-4" />
                </Button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
