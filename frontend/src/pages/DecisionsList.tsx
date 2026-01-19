import React, { useEffect, useState } from 'react';
import { useDecisionStore } from '../store';
import DecisionCard from '../components/DecisionCard';

export default function DecisionsList() {
  const { decisions, loading, fetchDecisions, searchDecisions } = useDecisionStore();
  const [searchQuery, setSearchQuery] = useState('');
  const [lastRefresh, setLastRefresh] = useState(new Date());

  useEffect(() => {
    fetchDecisions();
    
    // Auto-refresh decisions every 5 seconds
    const interval = setInterval(() => {
      fetchDecisions();
      setLastRefresh(new Date());
    }, 5000);
    
    return () => clearInterval(interval);
  }, []);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      searchDecisions(searchQuery);
    } else {
      fetchDecisions();
    }
  };

  const handleManualRefresh = () => {
    fetchDecisions();
    setLastRefresh(new Date());
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-start">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Decisions</h1>
          <p className="mt-2 text-gray-600">Browse and manage your organizational decisions</p>
        </div>
        <button
          onClick={handleManualRefresh}
          className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition text-sm"
          title="Refresh decisions"
        >
          🔄 Refresh
        </button>
      </div>

      <form onSubmit={handleSearch} className="flex gap-2">
        <input
          type="text"
          placeholder="Search decisions..."
          value={searchQuery}
          onChange={(e: React.ChangeEvent<HTMLInputElement>) => setSearchQuery(e.target.value)}
          className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <button
          type="submit"
          className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
        >
          Search
        </button>
      </form>

      <div className="text-xs text-gray-400">Last updated: {lastRefresh.toLocaleTimeString()}</div>

      {loading ? (
        <div className="text-center py-12">
          <p className="text-gray-500">Loading decisions...</p>
        </div>
      ) : decisions.length === 0 ? (
        <div className="text-center py-12">
          <p className="text-gray-500">No decisions found</p>
        </div>
      ) : (
        <div className="grid gap-4">
          {decisions.map((decision: any) => (
            <DecisionCard key={decision.id} decision={decision} />
          ))}
        </div>
      )}
    </div>
  );
}
