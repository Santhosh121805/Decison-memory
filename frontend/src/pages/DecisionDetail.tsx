import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { useDecisionStore } from '../store';
import { format } from 'date-fns';

export default function DecisionDetail() {
  const { id } = useParams<{ id: string }>();
  const { currentDecision, loading, fetchDecision, askDecision } = useDecisionStore();
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [answerLoading, setAnswerLoading] = useState(false);

  useEffect(() => {
    if (id) {
      fetchDecision(id);
    }
  }, [id]);

  const handleAskQuestion = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!id || !question.trim()) return;

    setAnswerLoading(true);
    try {
      const result = await askDecision(id, question);
      setAnswer(result);
    } catch (error) {
      console.error('Error asking question:', error);
    } finally {
      setAnswerLoading(false);
    }
  };

  if (loading) {
    return <div className="text-center py-12">Loading decision...</div>;
  }

  if (!currentDecision) {
    return <div className="text-center py-12">Decision not found</div>;
  }

  const decision = currentDecision;

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <div className="bg-white rounded-lg shadow p-6">
        <div className="mb-4">
          <div className="flex items-center gap-4 mb-2">
            <h1 className="text-3xl font-bold">{decision.title}</h1>
            <span
              className={`px-3 py-1 rounded-full text-sm font-semibold ${
                decision.status === 'ACTIVE'
                  ? 'bg-green-100 text-green-800'
                  : 'bg-red-100 text-red-800'
              }`}
            >
              {decision.status}
            </span>
          </div>
          <p className="text-gray-500">
            Created on {format(new Date(decision.created_at), 'PPP')}
          </p>
        </div>

        <div className="bg-gray-50 p-4 rounded mb-6">
          <h3 className="font-semibold text-gray-900 mb-2">Context</h3>
          <p className="text-gray-700">{decision.context}</p>
        </div>

        <div className="grid grid-cols-2 gap-6 mb-6">
          <div>
            <h3 className="font-semibold text-gray-900 mb-3">Chosen Option</h3>
            <p className="text-gray-700 mb-2">{decision.chosen_option.description}</p>
            {decision.chosen_option.pros.length > 0 && (
              <div className="mb-3">
                <p className="text-sm font-semibold text-gray-600">Pros:</p>
                <ul className="list-disc list-inside text-sm text-gray-600">
                  {decision.chosen_option.pros.map((pro, i) => (
                    <li key={i}>{pro}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          <div>
            <h3 className="font-semibold text-gray-900 mb-3">Confidence</h3>
            <div className="flex items-center gap-2">
              <div className="flex-1 bg-gray-200 rounded-full h-2">
                <div
                  className="bg-blue-600 h-2 rounded-full"
                  style={{ width: `${decision.confidence * 100}%` }}
                />
              </div>
              <span className="text-sm font-semibold">{(decision.confidence * 100).toFixed(0)}%</span>
            </div>
          </div>
        </div>

        {decision.rejected_options.length > 0 && (
          <div className="mb-6">
            <h3 className="font-semibold text-gray-900 mb-3">Rejected Options</h3>
            <div className="space-y-3">
              {decision.rejected_options.map((option, i) => (
                <div key={i} className="p-3 border border-gray-200 rounded">
                  <p className="font-semibold text-gray-700">{option.description}</p>
                  {option.cons.length > 0 && (
                    <ul className="list-disc list-inside text-sm text-gray-600 mt-1">
                      {option.cons.map((con, j) => (
                        <li key={j}>{con}</li>
                      ))}
                    </ul>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {decision.assumptions.length > 0 && (
          <div className="mb-6">
            <h3 className="font-semibold text-gray-900 mb-3">Assumptions</h3>
            <div className="space-y-2">
              {decision.assumptions.map((assumption) => (
                <div
                  key={assumption.id}
                  className={`p-3 rounded border ${
                    assumption.status === 'VALID'
                      ? 'bg-green-50 border-green-200'
                      : 'bg-red-50 border-red-200'
                  }`}
                >
                  <div className="flex items-start justify-between">
                    <p className="text-gray-700">{assumption.statement}</p>
                    <span className="text-xs font-semibold text-gray-600">{assumption.status}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {decision.tags.length > 0 && (
          <div className="mb-6">
            <h3 className="font-semibold text-gray-900 mb-3">Tags</h3>
            <div className="flex flex-wrap gap-2">
              {decision.tags.map((tag) => (
                <span key={tag} className="px-3 py-1 bg-gray-100 text-gray-700 rounded-full text-sm">
                  {tag}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>

      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-2xl font-bold mb-4">Ask About This Decision</h2>
        <form onSubmit={handleAskQuestion} className="space-y-4">
          <div>
            <textarea
              placeholder="Ask why this decision was made, what alternatives were considered, etc."
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              rows={3}
            />
          </div>
          <button
            type="submit"
            disabled={answerLoading || !question.trim()}
            className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 transition"
          >
            {answerLoading ? 'Thinking...' : 'Ask'}
          </button>
        </form>

        {answer && (
          <div className="mt-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
            <h3 className="font-semibold text-gray-900 mb-2">Answer:</h3>
            <p className="text-gray-700">{answer}</p>
          </div>
        )}
      </div>
    </div>
  );
}
