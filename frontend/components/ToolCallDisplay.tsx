import { useState } from 'react';
import type { ToolCall } from '@/lib/types';

interface ToolCallDisplayProps {
  toolCall: ToolCall;
}

export default function ToolCallDisplay({ toolCall }: ToolCallDisplayProps) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="mt-1">
      <button
        onClick={() => setExpanded(!expanded)}
        className="tool-call-badge cursor-pointer hover:bg-green-200 transition-colors"
      >
        {toolCall.tool}
        <span className="ml-1">{expanded ? '▼' : '▶'}</span>
      </button>
      {expanded && (
        <div className="mt-1 p-2 bg-gray-50 rounded text-xs font-mono">
          <div className="text-gray-500 mb-1">Parameters:</div>
          <pre className="text-gray-700">
            {JSON.stringify(toolCall.parameters, null, 2)}
          </pre>
          <div className="text-gray-500 mt-2 mb-1">Result:</div>
          <pre className="text-gray-700">
            {JSON.stringify(toolCall.result, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}
