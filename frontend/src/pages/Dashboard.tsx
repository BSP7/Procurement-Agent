import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { getWorkflows, startWorkflow } from '../api/client';
import { Play, Activity } from 'lucide-react';

export default function Dashboard() {
  const [request, setRequest] = useState('');
  const queryClient = useQueryClient();
  
  const { data: workflows, isLoading } = useQuery({
    queryKey: ['workflows'],
    queryFn: getWorkflows,
    refetchInterval: 3000
  });

  const mutation = useMutation({
    mutationFn: startWorkflow,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['workflows'] });
      setRequest('');
    }
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (request.trim()) mutation.mutate(request);
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div className="bg-slate-800 p-6 rounded-xl border border-slate-700 shadow-xl">
        <h2 className="text-2xl font-bold mb-4 flex items-center gap-2">
          <Play className="text-blue-400" /> New Procurement Request
        </h2>
        <form onSubmit={handleSubmit} className="flex gap-4">
          <input 
            type="text" 
            value={request}
            onChange={(e) => setRequest(e.target.value)}
            placeholder="E.g., We need 10 Dell XPS laptops for the engineering team"
            className="flex-1 bg-slate-900 border border-slate-700 rounded-lg p-3 focus:outline-none focus:border-blue-500 transition-colors"
          />
          <button 
            type="submit" 
            disabled={mutation.isPending || !request.trim()}
            className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-medium transition-colors disabled:opacity-50"
          >
            Start Workflow
          </button>
        </form>
      </div>

      <div className="space-y-4">
        <h3 className="text-xl font-bold flex items-center gap-2">
          <Activity className="text-indigo-400" /> Active Workflows
        </h3>
        {isLoading ? (
          <div className="text-slate-400">Loading workflows...</div>
        ) : (
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {workflows?.map((wf: any) => (
              <Link 
                to={`/workflow/${wf.id}`} 
                key={wf.id}
                className="block bg-slate-800 p-5 rounded-xl border border-slate-700 hover:border-blue-500 transition-all hover:-translate-y-1 group"
              >
                <div className="flex justify-between items-start mb-2">
                  <span className={`px-2 py-1 text-xs font-semibold rounded-full ${
                    wf.status === 'completed' ? 'bg-green-500/20 text-green-400' :
                    wf.status === 'failed' ? 'bg-red-500/20 text-red-400' :
                    'bg-blue-500/20 text-blue-400'
                  }`}>
                    {wf.status.toUpperCase()}
                  </span>
                  <span className="text-xs text-slate-500 font-mono">{wf.id.slice(0,8)}</span>
                </div>
                <p className="text-slate-300 line-clamp-2 mt-3 text-sm">{wf.request}</p>
                <div className="mt-4 text-sm text-slate-400 flex items-center gap-2">
                  {wf.status !== 'completed' && wf.status !== 'failed' && (
                    <span className="w-2 h-2 rounded-full bg-indigo-500 animate-pulse"></span>
                  )}
                  Agent: <span className="font-medium text-slate-200">{wf.current_agent || (wf.status === 'completed' ? 'Done' : 'None')}</span>
                </div>
              </Link>
            ))}
            {workflows?.length === 0 && (
              <div className="col-span-full text-slate-500 text-center py-10 bg-slate-800/50 rounded-xl border border-slate-700 border-dashed">
                No active workflows. Submit a request to start.
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
