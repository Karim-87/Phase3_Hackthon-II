import { useState, useCallback, useRef } from 'react';
import { sendChatMessage, ApiError } from '@/lib/api';
import type { Message } from '@/lib/types';
import MessageList from './MessageList';
import MessageInput from './MessageInput';
import LoadingIndicator from './LoadingIndicator';
import ErrorMessage from './ErrorMessage';

interface ChatProps {
  userId: string;
}

export default function Chat({ userId }: ChatProps) {
  const [conversationId, setConversationId] = useState<number | null>(() => {
    if (typeof window === 'undefined') return null;
    const stored = localStorage.getItem('conversationId');
    return stored ? parseInt(stored, 10) : null;
  });
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const lastMessageRef = useRef<string>('');

  const handleSendMessage = useCallback(
    async (text: string) => {
      if (!text.trim()) return;

      setLoading(true);
      setError(null);
      lastMessageRef.current = text;

      const userMessage: Message = {
        role: 'user',
        content: text,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, userMessage]);

      try {
        const response = await sendChatMessage(userId, {
          conversation_id: conversationId,
          message: text,
        });

        if (!conversationId) {
          setConversationId(response.conversation_id);
          localStorage.setItem(
            'conversationId',
            String(response.conversation_id)
          );
        }

        const assistantMessage: Message = {
          role: 'assistant',
          content: response.response,
          tool_calls: response.tool_calls,
          timestamp: new Date(),
        };
        setMessages((prev) => [...prev, assistantMessage]);
      } catch (err) {
        if (err instanceof ApiError) {
          setError(err.message);
        } else {
          setError('Failed to send message. Please try again.');
        }
      } finally {
        setLoading(false);
      }
    },
    [userId, conversationId]
  );

  const handleRetry = useCallback(() => {
    if (lastMessageRef.current) {
      setMessages((prev) => prev.slice(0, -1)); // Remove failed user message
      handleSendMessage(lastMessageRef.current);
    }
  }, [handleSendMessage]);

  return (
    <div className="chat-container">
      <MessageList messages={messages} />
      {loading && (
        <div className="px-4">
          <LoadingIndicator />
        </div>
      )}
      {error && (
        <ErrorMessage
          message={error}
          onRetry={handleRetry}
          onDismiss={() => setError(null)}
        />
      )}
      <MessageInput onSend={handleSendMessage} disabled={loading} />
    </div>
  );
}
