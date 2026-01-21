import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Clock, CheckCircle, XCircle, Loader2, Eye } from 'lucide-react';

export default function JobCard({ job }) {
  const navigate = useNavigate();

  const getStatusIcon = () => {
    switch (job.status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-600" />;
      case 'failed':
        return <XCircle className="w-5 h-5 text-red-600" />;
      case 'processing':
        return <Loader2 className="w-5 h-5 text-blue-600 animate-spin" />;
      default:
        return <Clock className="w-5 h-5 text-gray-600" />;
    }
  };

  const getStatusColor = () => {
    switch (job.status) {
      case 'completed':
        return 'bg-green-100 text-green-800';
      case 'failed':
        return 'bg-red-100 text-red-800';
      case 'processing':
        return 'bg-blue-100 text-blue-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const handleClick = () => {
    if (job.status === 'completed') {
      navigate(`/jobs/${job.id}/results`);
    } else {
      navigate(`/jobs/${job.id}`);
    }
  };

  return (
    <div
      onClick={handleClick}
      className="bg-white border border-gray-200 rounded-lg p-6 hover:border-primary-500 hover:shadow-md transition-all cursor-pointer"
    >
      <div className="flex justify-between items-start mb-4">
        <div className="flex-1">
          <h3 className="font-semibold text-gray-900 mb-2">
            {job.subreddits.map((s) => `r/${s}`).join(', ')}
          </h3>
          <p className="text-sm text-gray-600">
            Time range: {job.time_filter} • Max posts: {job.max_posts}
          </p>
        </div>
        <div className="flex items-center gap-2">
          {getStatusIcon()}
          <span className={`text-xs font-medium px-2 py-1 rounded ${getStatusColor()}`}>
            {job.status}
          </span>
        </div>
      </div>

      {/* Progress bar */}
      {job.status === 'processing' && (
        <div className="mb-4">
          <div className="flex justify-between text-sm text-gray-600 mb-1">
            <span>{job.current_step || 'Processing...'}</span>
            <span>{job.progress}%</span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className="bg-blue-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${job.progress}%` }}
            />
          </div>
        </div>
      )}

      {/* Results summary */}
      {job.status === 'completed' && (
        <div className="bg-gray-50 rounded-lg p-3 mb-4">
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <span className="text-gray-600">Products Found:</span>
              <span className="font-semibold text-gray-900 ml-2">
                {job.total_products_found}
              </span>
            </div>
            <div>
              <span className="text-gray-600">Threads:</span>
              <span className="font-semibold text-gray-900 ml-2">
                {job.total_threads_analyzed}
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Error message */}
      {job.status === 'failed' && job.error_message && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-3 mb-4">
          <p className="text-sm text-red-800">{job.error_message}</p>
        </div>
      )}

      {/* Footer */}
      <div className="flex justify-between items-center text-sm text-gray-600">
        <span>Created {formatDate(job.created_at)}</span>
        {job.status === 'completed' && (
          <button className="text-primary-600 hover:text-primary-700 font-medium flex items-center gap-1">
            <Eye className="w-4 h-4" />
            View Results
          </button>
        )}
      </div>
    </div>
  );
}
