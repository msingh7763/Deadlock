import { useEffect, useRef, useCallback, useState } from "react";

export function useSSE<T>(url: string | null) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const sourceRef = useRef<EventSource | null>(null);

  useEffect(() => {
    if (!url) return;
    const source = new EventSource(url);
    sourceRef.current = source;

    source.onopen = () => setIsConnected(true);
    source.onmessage = (event) => {
      try {
        setData(JSON.parse(event.data));
      } catch (err) {
        console.error("Failed to parse SSE payload", err);
      }
    };
    source.onerror = () => {
      setError("SSE connection error");
      setIsConnected(false);
    };

    return () => {
      source.close();
      setIsConnected(false);
    };
  }, [url]);

  const close = useCallback(() => {
    sourceRef.current?.close();
  }, []);

  return { data, error, isConnected, close };
}
