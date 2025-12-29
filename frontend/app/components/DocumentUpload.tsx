'use client';

import { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, Loader2, CheckCircle, XCircle } from 'lucide-react';
import { uploadDocument } from '@/app/lib/api';
import axios from 'axios';

export default function DocumentUpload() {
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState<{
    type: 'success' | 'error';
    text: string;
  } | null>(null);

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    if (acceptedFiles.length === 0) return;

    const file = acceptedFiles[0];
    setUploading(true);
    setMessage(null);

    try {
      const response = await uploadDocument(file);
      setMessage({
        type: 'success',
        text: `Successfully processed ${response.chunks_count} chunks from ${response.filename}`,
      });
    } catch (error: unknown) {
      const errorMessage = error instanceof Error ? error.message : 'Upload failed. Please try again.';
      const detailMessage = axios.isAxiosError(error) ? error.response?.data?.detail : undefined;
      setMessage({
        type: 'error',
        text: detailMessage || errorMessage,
      });
    } finally {
      setUploading(false);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
    },
    maxFiles: 1,
    disabled: uploading,
  });

  return (
    <div className="w-full max-w-2xl mx-auto p-6">
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-lg p-12 text-center cursor-pointer transition-all ${isDragActive
          ? 'border-blue-500 bg-blue-50'
          : 'border-gray-300 hover:border-gray-400 hover:bg-gray-50'
          } ${uploading ? 'opacity-50 cursor-not-allowed' : ''}`}
      >
        <input {...getInputProps()} />

        {uploading ? (
          <div className="flex flex-col items-center gap-4">
            <Loader2 className="w-12 h-12 text-blue-500 animate-spin" />
            <p className="text-gray-600">Processing document...</p>
            <p className="text-sm text-gray-400">This may take a moment</p>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-4">
            {isDragActive ? (
              <>
                <Upload className="w-12 h-12 text-blue-500" />
                <p className="text-lg text-blue-600 font-medium">
                  Drop the PDF here...
                </p>
              </>
            ) : (
              <>
                <FileText className="w-12 h-12 text-gray-400" />
                <p className="text-lg text-gray-700 font-medium">
                  Drag & drop a PDF here, or click to select
                </p>
                <p className="text-sm text-gray-500">PDF files only • Max 10MB</p>
              </>
            )}
          </div>
        )}
      </div>

      {message && (
        <div
          className={`mt-4 p-4 rounded-lg flex items-start gap-3 ${message.type === 'success'
            ? 'bg-green-50 text-green-800 border border-green-200'
            : 'bg-red-50 text-red-800 border border-red-200'
            }`}
        >
          {message.type === 'success' ? (
            <CheckCircle className="w-5 h-5 flex-shrink-0 mt-0.5" />
          ) : (
            <XCircle className="w-5 h-5 flex-shrink-0 mt-0.5" />
          )}
          <p className="text-sm">{message.text}</p>
        </div>
      )}
    </div>
  );
}