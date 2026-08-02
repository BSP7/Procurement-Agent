import { useEffect, useRef, useState } from 'react';

export function useSSE(workflowId: string | undefined) {
  const [data, setData] = useState<any[]>([]);
  const [connected, setConnected] = useState(false);
  const eventSourceRef = useRef<EventSource | null>(null);

  useEffect(() => {
    if (!workflowId) return;

    let retryTimeout: NodeJS.Timeout;

    const connect = () => {
      const url = `http://localhost:8000/api/v1/workflows/${workflowId}/stream`;
      eventSourceRef.current = new EventSource(url);

      eventSourceRef.current.onopen = () => {
        setConnected(true);
      };

      eventSourceRef.current.onmessage = (event) => {
        try {
          const parsedData = JSON.parse(event.data);
          if (parsedData.error) {
             console.error("SSE Error:", parsedData.error);
          } else {
             setData(prev => [...prev, parsedData]);
          }
        } catch (e) {
          console.error("Error parsing SSE data", e);
        }
      };

      eventSourceRef.current.onerror = (err) => {
        console.error("SSE Connection Error", err);
        setConnected(false);
        if (eventSourceRef.current) {
            eventSourceRef.current.close();
        }
        // Attempt reconnect after 3 seconds
        retryTimeout = setTimeout(connect, 3000);
      };
    };

    connect();

    return () => {
      clearTimeout(retryTimeout);
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
      }
    };
  }, [workflowId]);

  return { data, connected };
}
