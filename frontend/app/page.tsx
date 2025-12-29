// app/page.tsx
'use client';

import { useState } from 'react';
import DocumentUpload from '@/app/components/DocumentUpload';
import QueryInterface from '@/app/components/QueryInterface'
import { FileUp, MessageSquare } from 'lucide-react';

export default function Home() {
  const [activeTab, setActiveTab] = useState<'upload' | 'query'>('upload');

  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-6">
          <h1 className="text-3xl font-bold text-gray-900 text-center">
            📚 PDF Q&A Assistant
          </h1>
          <p className="text-gray-600 text-center mt-2">
            Upload your documents and ask questions using AI-powered RAG
          </p>
        </div>
      </div>

      <div className="container mx-auto px-4 py-12">
        {/* Tabs */}
        <div className="flex justify-center mb-8">
          <div className="bg-white rounded-lg shadow-md p-1 inline-flex">
            <button
              onClick={() => setActiveTab('upload')}
              className={`px-6 py-3 rounded-md transition-all flex items-center gap-2 ${activeTab === 'upload'
                ? 'bg-blue-500 text-white shadow-sm'
                : 'text-gray-600 hover:bg-gray-100'
                }`}
            >
              <FileUp className="w-4 h-4" />
              Upload Documents
            </button>
            <button
              onClick={() => setActiveTab('query')}
              className={`px-6 py-3 rounded-md transition-all flex items-center gap-2 ${activeTab === 'query'
                ? 'bg-blue-500 text-white shadow-sm'
                : 'text-gray-600 hover:bg-gray-100'
                }`}
            >
              <MessageSquare className="w-4 h-4" />
              Ask Questions
            </button>
          </div>
        </div>

        {/* Content */}
        <div className="max-w-6xl mx-auto">
          {activeTab === 'upload' ? <DocumentUpload /> : <QueryInterface />}
        </div>
      </div>

      {/* Footer */}
      <footer className="mt-auto py-6 text-center text-gray-500 text-sm">
        <p>Powered by FastAPI, Next.js, and OpenAI</p>
      </footer>
    </main>
  );
}