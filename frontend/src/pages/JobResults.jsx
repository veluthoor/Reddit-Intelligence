import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { ArrowLeft, TrendingUp, AlertCircle, ExternalLink, Sparkles, Target, Users } from 'lucide-react';
import { jobsAPI } from '../lib/api';

export default function JobResults() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [selectedProduct, setSelectedProduct] = useState(null);

  const { data, isLoading } = useQuery({
    queryKey: ['job-results', id],
    queryFn: () => jobsAPI.getResults(id).then(res => res.data),
    enabled: !!id,
  });

  if (isLoading) {
    return <div className="flex items-center justify-center h-64">Loading...</div>;
  }

  const { job, insights, summary } = data || {};

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <button
        onClick={() => navigate('/dashboard')}
        className="flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-6"
      >
        <ArrowLeft className="w-5 h-5" />
        Back to Dashboard
      </button>

      {/* Job Info */}
      <div className="bg-white rounded-lg border border-gray-200 p-6 mb-6">
        <div className="flex justify-between items-start mb-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Analysis Results</h1>
            <p className="text-gray-600 mt-1">
              Subreddits: {job?.subreddits?.join(', ')}
            </p>
          </div>
          <span className="bg-green-100 text-green-800 px-3 py-1 rounded-full text-sm font-medium">
            Completed
          </span>
        </div>

        {/* Summary Stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-6">
          <SummaryStat label="Products Found" value={summary?.total_products || 0} />
          <SummaryStat label="High Opportunity" value={summary?.high_opportunity_products || 0} />
          <SummaryStat label="Pain Points" value={summary?.total_pain_points || 0} />
          <SummaryStat label="Time Range" value={summary?.time_range || 'N/A'} />
        </div>
      </div>

      {/* Insights Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Products List */}
        <div className="lg:col-span-1">
          <div className="bg-white rounded-lg border border-gray-200 p-4">
            <h2 className="text-lg font-bold text-gray-900 mb-4">Products ({insights?.length || 0})</h2>
            <div className="space-y-2 max-h-[600px] overflow-y-auto">
              {insights?.map((insight) => (
                <ProductListItem
                  key={insight.id}
                  insight={insight}
                  isSelected={selectedProduct?.id === insight.id}
                  onClick={() => setSelectedProduct(insight)}
                />
              ))}
            </div>
          </div>
        </div>

        {/* Product Details */}
        <div className="lg:col-span-2">
          {selectedProduct ? (
            <ProductDetails insight={selectedProduct} />
          ) : (
            <div className="bg-white rounded-lg border border-gray-200 p-12 text-center">
              <TrendingUp className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                Select a product to view details
              </h3>
              <p className="text-gray-600">
                Click on any product from the list to see pain points and threads
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function SummaryStat({ label, value }) {
  return (
    <div>
      <div className="text-2xl font-bold text-gray-900">{value}</div>
      <div className="text-sm text-gray-600">{label}</div>
    </div>
  );
}

function ProductListItem({ insight, isSelected, onClick }) {
  const getScoreColor = (score) => {
    if (score >= 7) return 'text-green-600 bg-green-50';
    if (score >= 4) return 'text-yellow-600 bg-yellow-50';
    return 'text-gray-600 bg-gray-50';
  };

  return (
    <button
      onClick={onClick}
      className={`w-full text-left p-3 rounded-lg border transition-all ${
        isSelected
          ? 'border-primary-500 bg-primary-50'
          : 'border-gray-200 hover:border-gray-300 hover:bg-gray-50'
      }`}
    >
      <div className="flex justify-between items-start mb-2">
        <h3 className="font-medium text-gray-900">{insight.product_name}</h3>
        {insight.market_validation_score && (
          <span
            className={`text-xs font-medium px-2 py-1 rounded ${getScoreColor(
              insight.market_validation_score
            )}`}
          >
            {insight.market_validation_score.toFixed(1)}
          </span>
        )}
      </div>
      <div className="text-sm text-gray-600">
        {insight.mentions_count} mentions • {insight.threads?.length || 0} threads
      </div>
    </button>
  );
}

function ProductDetails({ insight }) {
  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6 space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-gray-900 mb-2">{insight.product_name}</h2>
        <div className="flex flex-wrap gap-2">
          {insight.subreddits?.map((sub) => (
            <span key={sub} className="bg-gray-100 text-gray-700 px-2 py-1 rounded text-sm">
              r/{sub}
            </span>
          ))}
        </div>
      </div>

      {/* Validation Score */}
      {insight.market_validation_score && (
        <div className="bg-primary-50 border border-primary-200 rounded-lg p-4">
          <div className="flex items-center gap-2 mb-2">
            <Sparkles className="w-5 h-5 text-primary-600" />
            <h3 className="font-semibold text-primary-900">Market Validation Score</h3>
          </div>
          <div className="text-3xl font-bold text-primary-600">
            {insight.market_validation_score.toFixed(1)}/10
          </div>
        </div>
      )}

      {/* Pain Points */}
      {insight.pain_points_summary && insight.pain_points_summary.length > 0 && (
        <div>
          <div className="flex items-center gap-2 mb-3">
            <AlertCircle className="w-5 h-5 text-red-600" />
            <h3 className="font-semibold text-gray-900">Pain Points</h3>
          </div>
          <div className="space-y-3">
            {insight.pain_points_summary.map((pp, idx) => (
              <PainPointCard key={idx} painPoint={pp} />
            ))}
          </div>
        </div>
      )}

      {/* Opportunity Areas */}
      {insight.opportunity_areas && insight.opportunity_areas.length > 0 && (
        <div>
          <div className="flex items-center gap-2 mb-3">
            <Target className="w-5 h-5 text-green-600" />
            <h3 className="font-semibold text-gray-900">Opportunity Areas</h3>
          </div>
          <ul className="space-y-2">
            {insight.opportunity_areas.map((area, idx) => (
              <li key={idx} className="flex items-start gap-2">
                <span className="text-green-600 mt-1">•</span>
                <span className="text-gray-700">{area}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Target Segments */}
      {insight.target_segments && insight.target_segments.length > 0 && (
        <div>
          <div className="flex items-center gap-2 mb-3">
            <Users className="w-5 h-5 text-purple-600" />
            <h3 className="font-semibold text-gray-900">Target Segments</h3>
          </div>
          <div className="flex flex-wrap gap-2">
            {insight.target_segments.map((segment, idx) => (
              <span key={idx} className="bg-purple-100 text-purple-700 px-3 py-1 rounded-full text-sm">
                {segment}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Threads */}
      <div>
        <h3 className="font-semibold text-gray-900 mb-3">Reddit Threads to Read</h3>
        <div className="space-y-3">
          {insight.threads?.slice(0, 5).map((thread, idx) => (
            <ThreadCard key={idx} thread={thread} />
          ))}
        </div>
      </div>
    </div>
  );
}

function PainPointCard({ painPoint }) {
  const severityColors = {
    High: 'bg-red-100 text-red-700 border-red-200',
    Medium: 'bg-yellow-100 text-yellow-700 border-yellow-200',
    Low: 'bg-gray-100 text-gray-700 border-gray-200',
  };

  return (
    <div className="border border-gray-200 rounded-lg p-4">
      <div className="flex justify-between items-start mb-2">
        <h4 className="font-medium text-gray-900">{painPoint.category}</h4>
        <span className={`text-xs px-2 py-1 rounded border ${severityColors[painPoint.severity]}`}>
          {painPoint.severity}
        </span>
      </div>
      <p className="text-sm text-gray-700">{painPoint.description}</p>
      {painPoint.frequency && (
        <p className="text-xs text-gray-500 mt-2">Frequency: {painPoint.frequency}</p>
      )}
    </div>
  );
}

function ThreadCard({ thread }) {
  return (
    <a
      href={thread.url}
      target="_blank"
      rel="noopener noreferrer"
      className="block border border-gray-200 rounded-lg p-4 hover:border-primary-500 hover:bg-primary-50 transition-all"
    >
      <div className="flex justify-between items-start mb-2">
        <h4 className="font-medium text-gray-900 flex-1 mr-2">{thread.title}</h4>
        <ExternalLink className="w-4 h-4 text-gray-400 flex-shrink-0" />
      </div>
      <div className="flex items-center gap-4 text-sm text-gray-600">
        <span>r/{thread.subreddit}</span>
        <span>↑ {thread.score}</span>
        <span>💬 {thread.num_comments}</span>
      </div>
    </a>
  );
}
