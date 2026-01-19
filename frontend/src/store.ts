import { create } from 'zustand';
import axios from 'axios';

const API_URL: string = (import.meta.env.VITE_API_URL as string) || 'http://localhost:8000';

export interface User {
  id: string;
  email: string;
  name: string;
  avatar_url?: string;
  created_at: string;
}

export interface Option {
  description: string;
  pros: string[];
  cons: string[];
  reasoning?: string;
}

export interface Assumption {
  id: string;
  statement: string;
  conditions: Record<string, any>;
  valid_until?: string;
  status: 'VALID' | 'BROKEN' | 'UNKNOWN';
  watchers: any[];
  created_at: string;
  updated_at: string;
}

export interface Decision {
  id: string;
  title: string;
  context: string;
  chosen_option: Option;
  rejected_options: Option[];
  confidence: number;
  status: 'ACTIVE' | 'INVALIDATED' | 'SUPERSEDED';
  created_at: string;
  review_at?: string;
  tags: string[];
  linked_artifacts: any[];
  owner: User;
  assumptions: Assumption[];
}

interface DecisionStore {
  decisions: Decision[];
  currentDecision: Decision | null;
  loading: boolean;
  error: string | null;
  currentUser: User | null;

  // Actions
  setCurrentUser: (user: User | null) => void;
  fetchDecisions: () => Promise<void>;
  fetchDecision: (id: string) => Promise<void>;
  createDecision: (data: any) => Promise<void>;
  updateDecision: (id: string, data: any) => Promise<void>;
  invalidateDecision: (id: string, reason: string) => Promise<void>;
  searchDecisions: (query: string) => Promise<void>;
  askDecision: (id: string, question: string) => Promise<string>;
}

export const useDecisionStore = create<DecisionStore>((set: any) => ({
  decisions: [],
  currentDecision: null,
  loading: false,
  error: null,
  currentUser: null,

  setCurrentUser: (user: User | null) => set({ currentUser: user }),

  fetchDecisions: async () => {
    set({ loading: true, error: null });
    try {
      const response = await axios.get(`${API_URL}/api/decisions`);
      set({ decisions: response.data.items, loading: false });
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },

  fetchDecision: async (id: string) => {
    set({ loading: true, error: null });
    try {
      const response = await axios.get(`${API_URL}/api/decisions/${id}`);
      set({ currentDecision: response.data, loading: false });
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },

  createDecision: async (data: any) => {
    set({ loading: true, error: null });
    try {
      const response = await axios.post(`${API_URL}/api/decisions`, data, {
        params: { user_id: (window as any).userId },
      });
      set((state: any) => ({
        decisions: [response.data, ...state.decisions],
        loading: false,
      }));
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },

  updateDecision: async (id: string, data: any) => {
    set({ loading: true, error: null });
    try {
      const response = await axios.put(`${API_URL}/api/decisions/${id}`, data, {
        params: { user_id: (window as any).userId },
      });
      set((state: any) => ({
        decisions: state.decisions.map((d: Decision) => (d.id === id ? response.data : d)),
        currentDecision: response.data,
        loading: false,
      }));
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },

  invalidateDecision: async (id: string, reason: string) => {
    set({ loading: true, error: null });
    try {
      const response = await axios.post(
        `${API_URL}/api/decisions/${id}/invalidate`,
        {},
        { params: { user_id: (window as any).userId, reason } }
      );
      set((state: any) => ({
        decisions: state.decisions.map((d: Decision) => (d.id === id ? response.data : d)),
        currentDecision: response.data,
        loading: false,
      }));
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },

  searchDecisions: async (query: string) => {
    set({ loading: true, error: null });
    try {
      const response = await axios.get(`${API_URL}/api/decisions/search`, {
        params: { query },
      });
      set({ decisions: response.data.results, loading: false });
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },

  askDecision: async (id: string, question: string) => {
    try {
      const response = await axios.post(
        `${API_URL}/api/decisions/${id}/question`,
        {},
        { params: { question } }
      );
      return response.data.answer;
    } catch (error: any) {
      throw new Error(error.message);
    }
  },
}));
