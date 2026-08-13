import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import Dashboard from './pages/Dashboard';
import WorkflowDetail from './pages/WorkflowDetail';
import Login from './pages/Login';
import { useAuthStore } from './store/authStore';
import { LogOut } from 'lucide-react';

import { ErrorBoundary } from './components/ErrorBoundary';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60 * 5, // 5 minutes
      refetchOnWindowFocus: false,
      retry: 2,
    },
  },
});

function App() {
  const token = useAuthStore((state) => state.token);
  const logout = useAuthStore((state) => state.logout);

  return (
    <ErrorBoundary>
      <QueryClientProvider client={queryClient}>
        <Router>
          <div className="min-h-screen bg-slate-900 text-white font-sans">
            <nav className="border-b border-slate-700 bg-slate-800 p-4 sticky top-0 z-50 shadow-md">
              <div className="max-w-6xl mx-auto flex items-center justify-between">
                <Link to="/" className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-indigo-500">
                  Agentic Procurement
                </Link>
                {token && (
                  <button 
                    onClick={logout}
                    className="flex items-center gap-2 text-sm text-slate-400 hover:text-white transition-colors"
                  >
                    <LogOut className="w-4 h-4" /> Sign Out
                  </button>
                )}
              </div>
            </nav>
            <main className="max-w-6xl mx-auto p-4 py-8">
              {!token ? (
                <Login />
              ) : (
                <Routes>
                  <Route path="/" element={<Dashboard />} />
                  <Route path="/workflow/:id" element={<WorkflowDetail />} />
                </Routes>
              )}
            </main>
          </div>
        </Router>
      </QueryClientProvider>
    </ErrorBoundary>
  );
}

export default App;
