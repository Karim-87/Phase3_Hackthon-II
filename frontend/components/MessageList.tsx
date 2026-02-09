import { useEffect, useRef } from 'react';
import type { Message as MessageType } from '@/lib/types';
import Message from './Message';

interface MessageListProps {
  messages: MessageType[];
}

export default function MessageList({ messages }: MessageListProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  return (
    <div className="message-list">
      {messages.length === 0 && (
        <div className="text-center text-gray-400 mt-20">
          <p className="text-lg font-medium">Welcome to Todo AI Chatbot</p>
          <p className="text-sm mt-2">
            Try saying &quot;Add a task to buy groceries&quot;
          </p>
        </div>
      )}
      {messages.map((msg, i) => (
        <Message key={i} message={msg} />
      ))}
      <div ref={bottomRef} />
    </div>
  );
}
