import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import DecisionsList from './pages/DecisionsList';
import DecisionDetail from './pages/DecisionDetail';
import DecisionForm from './pages/DecisionForm';
import './App.css';

export default function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <nav className="bg-white shadow">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
            <div className="flex justify-between items-center">
              <Link to="/" className="text-xl font-bold text-blue-600">
                Decision Memory OS
              </Link>
              <div className="flex gap-4">
                <Link to="/decisions" className="text-gray-600 hover:text-gray-900">
                  Decisions
                </Link>
                <Link to="/create" className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
                  New Decision
                </Link>
              </div>
            </div>
          </div>
        </nav>

        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <Routes>
            <Route path="/" element={<DecisionsList />} />
            <Route path="/decisions" element={<DecisionsList />} />
            <Route path="/decisions/:id" element={<DecisionDetail />} />
            <Route path="/create" element={<DecisionForm />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}
