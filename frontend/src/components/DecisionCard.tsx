import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Decision } from '../store';
import { format } from 'date-fns';

interface DecisionCardProps {
  decision: Decision;
}

export default function DecisionCard({ decision }: DecisionCardProps) {
  const navigate = useNavigate();

  return (
    <div
      onClick={() => navigate(`/decisions/${decision.id}`)}
      className="bg-white rounded-lg shadow p-6 cursor-pointer hover:shadow-lg transition"
    >
      <div className="flex items-start justify-between mb-3">
        <h3 className="text-lg font-semibold text-gray-900">{decision.title}</h3>
        <div className="flex items-center gap-2">
          <span
            className={`px-2 py-1 rounded text-sm font-semibold ${
              decision.status === 'ACTIVE'
                ? 'bg-green-100 text-green-800'
                : 'bg-red-100 text-red-800'
            }`}
          >
            {decision.status}
          </span>
        </div>
      </div>

      <p className="text-gray-600 text-sm mb-3 line-clamp-2">{decision.context}</p>

      <div className="grid grid-cols-3 gap-4 mb-3">
        <div>
          <p className="text-xs text-gray-500">Confidence</p>
          <p className="text-sm font-semibold text-gray-900">{(decision.confidence * 100).toFixed(0)}%</p>
        </div>
        <div>
          <p className="text-xs text-gray-500">Assumptions</p>
          <p className="text-sm font-semibold text-gray-900">{decision.assumptions.length}</p>
        </div>
        <div>
          <p className="text-xs text-gray-500">Created</p>
          <p className="text-sm font-semibold text-gray-900">
            {format(new Date(decision.created_at), 'MMM d')}
          </p>
        </div>
      </div>

      {decision.tags.length > 0 && (
        <div className="flex flex-wrap gap-1">
          {decision.tags.slice(0, 3).map((tag) => (
            <span key={tag} className="px-2 py-1 bg-gray-100 text-gray-700 text-xs rounded">
              {tag}
            </span>
          ))}
          {decision.tags.length > 3 && (
            <span className="px-2 py-1 bg-gray-100 text-gray-700 text-xs rounded">
              +{decision.tags.length - 3}
            </span>
          )}
        </div>
      )}
    </div>
  );
}
