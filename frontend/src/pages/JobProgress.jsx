import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { ArrowLeft, Loader2, CheckCircle, XCircle } from 'lucide-react';
import { jobsAPI } from '../lib/api';

export default function JobProgress() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [ws, setWs] = useState(null);
  const [progress, setProgress] = useState({ progress: 0, current_step: 'Starting...' });

  const { data: job, refetch } = useQuery({
    queryKey: ['job', id],
    queryFn: () => jobsAPI.get(id).then(res => res.data),
    enabled: !!id,
    refetchInterval: (data) => {
      // Stop refetching if job is completed or failed
      if (data?.status === 'completed' || data?.status === 'failed') {
        return false;
      }
      return 2000; // Refetch every 2 seconds
    },
  });

  // WebSocket connection for real-time updates
  useEffect(() => {
    if (!id) return;

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/jobs/${id}`;
    const websocket = new WebSocket(wsUrl);

    websocket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setProgress(data);

      // Refetch job data when status changes
      if (data.status === 'completed' || data.status === 'failed') {
        refetch();
      }
    };

    websocket.onerror = (error) => {
      console.log('WebSocket error:', error);
    };

    setWs(websocket);

    return () => {
      if (websocket) {
        websocket.close();
      }
    };
  }, [id, refetch]);

  // Redirect when completed
  useEffect(() => {
    if (job?.status === 'completed') {
      setTimeout(() => {
        navigate(`/jobs/${id}/results`);
      }, 2000);
    }
  }, [job?.status, id, navigate]);

  if (!job) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="w-8 h-8 animate-spin text-primary-600" />
      </div>
    );
  }

  const getStatusIcon = () => {
    switch (job.status) {
      case 'completed':
        return <CheckCircle className="w-12 h-12 text-green-600" />;
      case 'failed':
        return <XCircle className="w-12 h-12 text-red-600" />;
      default:
        return <Loader2 className="w-12 h-12 text-primary-600 animate-spin" />;
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <button
        onClick={() => navigate('/dashboard')}
        className="flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-6"
      >
        <ArrowLeft className="w-5 h-5" />
        Back to Dashboard
      </button>

      {/* Progress Card */}
      <div className="bg-white rounded-lg border border-gray-200 p-8">
        {/* Status Icon */}
        <div className="flex justify-center mb-6">
          {getStatusIcon()}
        </div>

        {/* Status Title */}
        <h1 className="text-2xl font-bold text-gray-900 text-center mb-2">
          {job.status === 'completed' && 'Analysis Complete!'}
          {job.status === 'failed' && 'Analysis Failed'}
          {job.status === 'processing' && 'Analyzing Reddit...'}
          {job.status === 'pending' && 'Starting Analysis...'}
        </h1>

        <p className="text-gray-600 text-center mb-8">
          {job.status === 'completed' && 'Redirecting to results...'}
          {job.status === 'failed' && job.error_message}
          {job.status === 'processing' && progress.current_step}
          {job.status === 'pending' && 'Your job will start shortly'}
        </p>

        {/* Progress Bar */}
        {(job.status === 'processing' || job.status === 'pending') && (
          <div className="mb-8">
            <div className="flex justify-between text-sm text-gray-600 mb-2">
              <span>{progress.current_step || job.current_step}</span>
              <span>{progress.progress || job.progress}%</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-3">
              <div
                className="bg-primary-600 h-3 rounded-full transition-all duration-300"
                style={{ width: `${progress.progress || job.progress}%` }}
              />
            </div>
          </div>
        )}

        {/* Job Details */}
        <div className="bg-gray-50 rounded-lg p-6">
          <h3 className="font-semibold text-gray-900 mb-4">Analysis Details</h3>
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <span className="text-gray-600">Subreddits:</span>
              <div className="font-medium text-gray-900 mt-1">
                {job.subreddits.map(s => `r/${s}`).join(', ')}
              </div>
            </div>
            <div>
              <span className="text-gray-600">Time Range:</span>
              <div className="font-medium text-gray-900 mt-1">{job.time_filter}</div>
            </div>
            <div>
              <span className="text-gray-600">Max Posts:</span>
              <div className="font-medium text-gray-900 mt-1">{job.max_posts}</div>
            </div>
            <div>
              <span className="text-gray-600">Status:</span>
              <div className="font-medium text-gray-900 mt-1 capitalize">{job.status}</div>
            </div>
          </div>
        </div>

        {/* Results Summary */}
        {job.status === 'completed' && (
          <div className="mt-6 bg-green-50 border border-green-200 rounded-lg p-6">
            <h3 className="font-semibold text-green-900 mb-4">Results Summary</h3>
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <span className="text-green-700">Products Found:</span>
                <div className="text-2xl font-bold text-green-900 mt-1">
                  {job.total_products_found}
                </div>
              </div>
              <div>
                <span className="text-green-700">Threads Analyzed:</span>
                <div className="text-2xl font-bold text-green-900 mt-1">
                  {job.total_threads_analyzed}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Action Button */}
        {job.status === 'completed' && (
          <button
            onClick={() => navigate(`/jobs/${id}/results`)}
            className="w-full mt-6 btn-primary"
          >
            View Results
          </button>
        )}

        {job.status === 'failed' && (
          <button
            onClick={() => navigate('/dashboard')}
            className="w-full mt-6 btn-secondary"
          >
            Back to Dashboard
          </button>
        )}
      </div>
    </div>
  );
}
