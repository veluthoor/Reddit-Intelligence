import React, { useState } from 'react';
import { X } from 'lucide-react';

export default function NewJobModal({ onClose, onSubmit, isLoading }) {
  const [subreddits, setSubreddits] = useState('');
  const [timeFilter, setTimeFilter] = useState('month');
  const [maxPosts, setMaxPosts] = useState(100);

  const handleSubmit = (e) => {
    e.preventDefault();

    const subredditList = subreddits
      .split(',')
      .map((s) => s.trim().replace(/^r\//, ''))
      .filter(Boolean);

    if (subredditList.length === 0) {
      alert('Please enter at least one subreddit');
      return;
    }

    onSubmit({
      subreddits: subredditList,
      time_filter: timeFilter,
      max_posts: maxPosts,
      min_upvotes: 5,
      min_comments: 3,
    });
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-2xl w-full p-6">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold text-gray-900">New Reddit Analysis</h2>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600"
            disabled={isLoading}
          >
            <X className="w-6 h-6" />
          </button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="space-y-6">
            {/* Subreddits */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Subreddits
                <span className="text-red-500">*</span>
              </label>
              <input
                type="text"
                value={subreddits}
                onChange={(e) => setSubreddits(e.target.value)}
                placeholder="e.g., saas, entrepreneur, startups"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                required
                disabled={isLoading}
              />
              <p className="text-sm text-gray-600 mt-1">
                Enter subreddit names separated by commas (max 10)
              </p>
            </div>

            {/* Time Filter */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Time Range
              </label>
              <select
                value={timeFilter}
                onChange={(e) => setTimeFilter(e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                disabled={isLoading}
              >
                <option value="day">Last 24 Hours</option>
                <option value="week">Last Week</option>
                <option value="month">Last Month</option>
                <option value="year">Last Year</option>
                <option value="all">All Time</option>
              </select>
            </div>

            {/* Max Posts */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Posts per Subreddit
              </label>
              <input
                type="number"
                value={maxPosts}
                onChange={(e) => setMaxPosts(parseInt(e.target.value))}
                min="10"
                max="500"
                step="10"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                disabled={isLoading}
              />
              <p className="text-sm text-gray-600 mt-1">
                Number of posts to analyze per subreddit (10-500)
              </p>
            </div>

            {/* Info Box */}
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <h4 className="font-medium text-blue-900 mb-2">What we'll find:</h4>
              <ul className="text-sm text-blue-800 space-y-1">
                <li>• Software products people are paying for</li>
                <li>• Pain points and complaints</li>
                <li>• Market validation scores</li>
                <li>• Reddit threads to read</li>
              </ul>
            </div>
          </div>

          {/* Actions */}
          <div className="flex justify-end gap-3 mt-6">
            <button
              type="button"
              onClick={onClose}
              className="px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50"
              disabled={isLoading}
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed"
              disabled={isLoading}
            >
              {isLoading ? 'Starting...' : 'Start Analysis'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
