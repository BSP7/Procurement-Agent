import React, { useEffect, useState } from 'react';

interface TraceViewerProps {
  workflowId: string;
}

export const TraceViewer: React.FC<TraceViewerProps> = ({ workflowId }) => {
  const [trace, setTrace] = useState<any[]>([]);

  useEffect(() => {
    // In a real implementation, this would connect to SSE for live updates
    fetch(`/api/v1/workflows/${workflowId}/trace`)
      .then(res => res.json())
      .then(data => setTrace(data.trace))
      .catch(console.error);
  }, [workflowId]);

  return (
    <div className="trace-viewer">
      <h2>Enterprise Trace Viewer</h2>
      <p>Workflow ID: {workflowId}</p>
      
      <div className="timeline">
        {trace.length === 0 ? (
          <p>No trace data available or workflow initializing...</p>
        ) : (
          trace.map((event, idx) => (
            <div key={idx} className={`trace-event ${event.type === 'human' ? 'human-action' : 'ai-action'}`}>
              <span className="timestamp">{event.timestamp}</span>
              <span className="actor">{event.actor || event.agent}</span>
              <span className="action">{event.action}</span>
              {event.governance_decision && (
                <div className="governance-overlay">
                  <strong>Policy:</strong> {event.governance_decision}
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
};
