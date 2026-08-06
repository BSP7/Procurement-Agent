import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useParams } from 'react-router-dom';
import { getWorkflow, getWorkflowReport } from '../api/client';
import { CheckCircle2, CircleDashed, Server, Settings, FileText, Briefcase, FileSignature, Download, Loader2 } from 'lucide-react';

const AGENT_ORDER = [
  { name: 'Planner', icon: Settings },
  { name: 'Requirement', icon: FileText },
  { name: 'Vendor', icon: Server },
  { name: 'Negotiation', icon: Briefcase },
  { name: 'PurchaseOrder', icon: FileSignature }
];

export default function WorkflowDetail() {
  const { id } = useParams();
  
  const { data: workflow, isLoading } = useQuery({
    queryKey: ['workflow', id],
    queryFn: () => getWorkflow(id!),
    refetchInterval: 3000
  });

  const [isExporting, setIsExporting] = useState(false);

  if (isLoading) return <div className="text-center py-20 animate-pulse text-slate-400">Loading details...</div>;
  if (!workflow) return <div className="text-center py-20 text-red-400">Workflow not found.</div>;

  const handleExport = async () => {
    if (!id) return;
    setIsExporting(true);
    try {
      const data = await getWorkflowReport(id, 'md');
      const blob = new Blob([data.report_markdown], { type: 'text/markdown' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `procurement_report_${id}.md`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      console.error("Failed to export report", err);
      alert("Failed to export report.");
    } finally {
      setIsExporting(false);
    }
  };

  const currentIndex = AGENT_ORDER.findIndex(a => a.name === workflow.current_agent);

  return (
    <div className="space-y-8 animate-in slide-in-from-bottom-4 duration-500">
      <div className="bg-slate-800 p-6 rounded-xl border border-slate-700 shadow-lg flex justify-between items-start">
        <div>
          <h1 className="text-2xl font-bold mb-3">{workflow.request}</h1>
          <div className="flex gap-4 text-sm text-slate-400">
            <span className="bg-slate-900 px-3 py-1 rounded-full border border-slate-700">ID: <span className="font-mono text-slate-300">{workflow.id}</span></span>
            <span className="bg-slate-900 px-3 py-1 rounded-full border border-slate-700">Status: <span className="text-blue-400 uppercase font-medium">{workflow.status}</span></span>
          </div>
        </div>
        
        {workflow.status === 'completed' && (
          <button
            onClick={handleExport}
            disabled={isExporting}
            className="flex items-center gap-2 bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isExporting ? <Loader2 className="animate-spin" size={18} /> : <Download size={18} />}
            Export Report
          </button>
        )}
      </div>

      <div className="bg-slate-800 p-8 rounded-xl border border-slate-700 shadow-lg">
        <h2 className="text-xl font-bold mb-8 flex items-center gap-2"><CircleDashed className="animate-spin-slow text-indigo-400" /> Execution Timeline</h2>
        
        <div className="relative pl-4">
          <div className="absolute left-[2.25rem] top-6 bottom-6 w-0.5 bg-slate-700"></div>

          <div className="space-y-12">
            {AGENT_ORDER.map((agent, index) => {
              const Icon = agent.icon;
              const isPast = workflow.status === 'completed' || (currentIndex !== -1 && index < currentIndex);
              const isCurrent = workflow.status !== 'completed' && index === currentIndex;
              
              return (
                <div key={agent.name} className={`relative flex items-start gap-6 transition-all duration-500 ${isPast || isCurrent ? 'opacity-100' : 'opacity-40'}`}>
                  <div className={`relative z-10 w-12 h-12 rounded-full flex items-center justify-center border-4 border-slate-800 transition-colors duration-500 ${
                    isPast ? 'bg-green-500 text-white' : 
                    isCurrent ? 'bg-blue-500 text-white shadow-[0_0_20px_rgba(59,130,246,0.5)]' : 
                    'bg-slate-700 text-slate-400'
                  }`}>
                    <Icon size={20} />
                  </div>
                  
                  <div className="flex-1 pt-2">
                    <h3 className="text-lg font-bold flex items-center gap-2">
                      {agent.name} Agent
                      {isCurrent && <span className="text-xs bg-blue-500/20 text-blue-400 px-2 py-1 rounded-full animate-pulse">Running</span>}
                      {isPast && <CheckCircle2 size={16} className="text-green-400" />}
                    </h3>
                    
                    {isPast && (
                      <div className="mt-3 bg-slate-900 rounded-lg p-4 border border-slate-700/50 text-sm text-slate-300 font-mono shadow-inner">
                        <span className="text-green-400">✓</span> Task executed successfully.
                      </div>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
