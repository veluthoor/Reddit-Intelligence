import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { Plus, TrendingUp, FileText, Clock, Loader2 } from 'lucide-react';
import { dashboardAPI, jobsAPI } from '../lib/api';
import toast from 'react-hot-toast';
import NewJobModal from '../components/NewJobModal';
import JobCard from '../components/JobCard';

export default function Dashboard() {
  const [showNewJobModal, setShowNewJobModal] = useState(false);
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const { data: stats, isLoading } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: () => dashboardAPI.getStats().then(res => res.data),
  });

  const createJobMutation = useMutation({
    mutationFn: (data) => jobsAPI.create(data),
    onSuccess: (response) => {
      queryClient.invalidateQueries(['dashboard-stats']);
      queryClient.invalidateQueries(['jobs']);
      toast.success('Scraping job started!');
      navigate(`/jobs/${response.data.id}`);
    },
    onError: (error) => {
      toast.error(error.response?.data?.detail || 'Failed to create job');
    },
  });

  const handleCreateJob = (data) => {
    createJobMutation.mutate(data);
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="w-8 h-8 animate-spin text-primary-600" />
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600 mt-1">Find software pain points from Reddit</p>
        </div>
        <button
          onClick={() => setShowNewJobModal(true)}
          className="bg-primary-600 text-white px-6 py-3 rounded-lg font-medium hover:bg-primary-700 flex items-center gap-2 transition-colors"
        >
          <Plus className="w-5 h-5" />
          New Analysis
        </button>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <StatCard
          icon={<FileText className="w-6 h-6" />}
          label="Total Jobs"
          value={stats?.total_jobs || 0}
          color="blue"
        />
        <StatCard
          icon={<Clock className="w-6 h-6" />}
          label="Completed"
          value={stats?.completed_jobs || 0}
          color="green"
        />
        <StatCard
          icon={<TrendingUp className="w-6 h-6" />}
          label="Products Found"
          value={stats?.total_products_found || 0}
          color="purple"
        />
        <StatCard
          icon={<FileText className="w-6 h-6" />}
          label="Threads Analyzed"
          value={stats?.total_threads_analyzed || 0}
          color="orange"
        />
      </div>

      {/* Recent Jobs */}
      <div>
        <h2 className="text-xl font-bold text-gray-900 mb-4">Recent Analyses</h2>
        {stats?.recent_jobs?.length === 0 ? (
          <div className="bg-white rounded-lg border border-gray-200 p-12 text-center">
            <TrendingUp className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No analyses yet</h3>
            <p className="text-gray-600 mb-4">
              Start your first Reddit analysis to discover software pain points
            </p>
            <button
              onClick={() => setShowNewJobModal(true)}
              className="bg-primary-600 text-white px-6 py-2 rounded-lg font-medium hover:bg-primary-700 inline-flex items-center gap-2"
            >
              <Plus className="w-5 h-5" />
              Create First Analysis
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-4">
            {stats?.recent_jobs?.map((job) => (
              <JobCard key={job.id} job={job} />
            ))}
          </div>
        )}
      </div>

      {/* New Job Modal */}
      {showNewJobModal && (
        <NewJobModal
          onClose={() => setShowNewJobModal(false)}
          onSubmit={handleCreateJob}
          isLoading={createJobMutation.isPending}
        />
      )}
    </div>
  );
}

function StatCard({ icon, label, value, color }) {
  const colorClasses = {
    blue: 'bg-blue-50 text-blue-600',
    green: 'bg-green-50 text-green-600',
    purple: 'bg-purple-50 text-purple-600',
    orange: 'bg-orange-50 text-orange-600',
  };

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6">
      <div className={`${colorClasses[color]} w-12 h-12 rounded-lg flex items-center justify-center mb-4`}>
        {icon}
      </div>
      <div className="text-2xl font-bold text-gray-900">{value}</div>
      <div className="text-sm text-gray-600">{label}</div>
    </div>
  );
}
