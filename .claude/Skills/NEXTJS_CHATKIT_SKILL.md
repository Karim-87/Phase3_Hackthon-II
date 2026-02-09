---
name: nextjs-chatkit
description: "Build modern chat interfaces using Next.js and OpenAI ChatKit. Use this skill when creating chat UIs, integrating ChatKit, or building frontend chat applications. Triggers: 'ChatKit', 'Next.js chat', 'chat UI', 'frontend chat', 'OpenAI ChatKit'."
license: MIT
---

# Next.js + OpenAI ChatKit Integration

## Overview

Build production-ready chat interfaces using Next.js and OpenAI ChatKit for seamless AI-powered conversations.

---

## Setup

### Installation

```bash
# Create Next.js app with TypeScript
npx create-next-app@latest my-chat-app --typescript --tailwind --app

cd my-chat-app

# Install ChatKit and dependencies
npm install @openai/chatkit axios
```

### Environment Variables

```env
# .env.local
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_OPENAI_DOMAIN_KEY=your-domain-key-here
```

### Domain Allowlist Configuration

**CRITICAL**: Before deploying, configure OpenAI domain allowlist:

1. Deploy your app to get a URL (e.g., Vercel)
2. Go to: https://platform.openai.com/settings/organization/security/domain-allowlist
3. Add your domain
4. Get the domain key
5. Set `NEXT_PUBLIC_OPENAI_DOMAIN_KEY`

---

## Project Structure

```
app/
├── page.tsx                 # Main chat page
├── layout.tsx              # Root layout
└── globals.css             # Global styles

components/
├── Chat.tsx                # Main chat component
├── MessageList.tsx         # Message display
├── MessageInput.tsx        # Input component
├── Message.tsx             # Single message
├── ToolCallDisplay.tsx     # Tool call visualization
├── LoadingIndicator.tsx    # Loading states
└── ErrorMessage.tsx        # Error display

lib/
├── api.ts                  # API client
├── chatkit.ts             # ChatKit config
├── auth.ts                # Auth utilities
└── types.ts               # TypeScript types
```

---

## Type Definitions

```typescript
// lib/types.ts

export interface Message {
  role: 'user' | 'assistant';
  content: string;
  tool_calls?: ToolCall[];
  timestamp: Date;
}

export interface ToolCall {
  tool: string;
  parameters: Record<string, any>;
  result: any;
}

export interface ChatRequest {
  conversation_id?: number;
  message: string;
}

export interface ChatResponse {
  conversation_id: number;
  response: string;
  tool_calls: ToolCall[];
}

export interface User {
  id: string;
  name: string;
  email: string;
}
```

---

## API Client

```typescript
// lib/api.ts

const API_URL = process.env.NEXT_PUBLIC_API_URL;

export class ApiError extends Error {
  constructor(
    public status: number,
    public message: string,
    public details?: any
  ) {
    super(message);
  }
}

export async function sendMessage(
  userId: string,
  request: ChatRequest
): Promise<ChatResponse> {
  const response = await fetch(`${API_URL}/api/${userId}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${getAuthToken()}`
    },
    body: JSON.stringify(request)
  });

  if (!response.ok) {
    const error = await response.json();
    throw new ApiError(
      response.status,
      error.message || 'Request failed',
      error.details
    );
  }

  return response.json();
}

function getAuthToken(): string {
  if (typeof window === 'undefined') return '';
  return localStorage.getItem('auth_token') || '';
}

export function setAuthToken(token: string) {
  if (typeof window === 'undefined') return;
  localStorage.setItem('auth_token', token);
}

export function clearAuthToken() {
  if (typeof window === 'undefined') return;
  localStorage.removeItem('auth_token');
}
```

---

## ChatKit Configuration

```typescript
// lib/chatkit.ts

import { ChatKitConfig } from '@openai/chatkit';

export const chatKitConfig: ChatKitConfig = {
  domainKey: process.env.NEXT_PUBLIC_OPENAI_DOMAIN_KEY!,
  apiUrl: process.env.NEXT_PUBLIC_API_URL!,
  // Additional configuration
};

// Validate environment variables
if (!process.env.NEXT_PUBLIC_OPENAI_DOMAIN_KEY) {
  console.error('NEXT_PUBLIC_OPENAI_DOMAIN_KEY is not set');
}

if (!process.env.NEXT_PUBLIC_API_URL) {
  console.error('NEXT_PUBLIC_API_URL is not set');
}
```

---

## Main Chat Component

```typescript
// components/Chat.tsx

'use client';

import { useState, useCallback, useEffect, useRef } from 'react';
import { sendMessage } from '@/lib/api';
import type { Message, ChatRequest } from '@/lib/types';
import MessageList from './MessageList';
import MessageInput from './MessageInput';
import ErrorMessage from './ErrorMessage';

interface ChatProps {
  userId: string;
}

export default function Chat({ userId }: ChatProps) {
  const [conversationId, setConversationId] = useState<number | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSendMessage = useCallback(async (text: string) => {
    if (!text.trim()) return;

    setLoading(true);
    setError(null);

    // Add user message immediately for better UX
    const userMessage: Message = {
      role: 'user',
      content: text,
      timestamp: new Date()
    };
    setMessages(prev => [...prev, userMessage]);

    try {
      // Send to backend
      const response = await sendMessage(userId, {
        conversation_id: conversationId,
        message: text
      });

      // Update conversation ID if new
      if (!conversationId) {
        setConversationId(response.conversation_id);
      }

      // Add assistant response
      const assistantMessage: Message = {
        role: 'assistant',
        content: response.response,
        tool_calls: response.tool_calls,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, assistantMessage]);

    } catch (err) {
      console.error('Failed to send message:', err);
      setError(
        err instanceof Error ? err.message : 'Failed to send message'
      );

      // Remove optimistic user message on error
      setMessages(prev => prev.slice(0, -1));
    } finally {
      setLoading(false);
    }
  }, [userId, conversationId]);

  return (
    <div className="flex flex-col h-full bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b px-6 py-4">
        <h1 className="text-xl font-semibold text-gray-800">
          Todo AI Assistant
        </h1>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-hidden">
        <MessageList messages={messages} loading={loading} />
      </div>

      {/* Error Display */}
      {error && (
        <div className="px-6">
          <ErrorMessage 
            message={error} 
            onDismiss={() => setError(null)} 
          />
        </div>
      )}

      {/* Input */}
      <div className="bg-white border-t">
        <MessageInput 
          onSend={handleSendMessage} 
          disabled={loading} 
        />
      </div>
    </div>
  );
}
```

---

## Message List Component

```typescript
// components/MessageList.tsx

'use client';

import { useEffect, useRef } from 'react';
import type { Message as MessageType } from '@/lib/types';
import Message from './Message';
import LoadingIndicator from './LoadingIndicator';

interface MessageListProps {
  messages: MessageType[];
  loading?: boolean;
}

export default function MessageList({ messages, loading }: MessageListProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  return (
    <div className="h-full overflow-y-auto px-6 py-4 space-y-4">
      {messages.length === 0 && !loading && (
        <div className="text-center text-gray-500 mt-8">
          <p className="text-lg">👋 Hi! I'm your task management assistant.</p>
          <p className="mt-2">Try saying "Add a task to buy groceries"</p>
        </div>
      )}

      {messages.map((message, index) => (
        <Message key={index} message={message} />
      ))}

      {loading && <LoadingIndicator />}

      <div ref={bottomRef} />
    </div>
  );
}
```

---

## Message Component

```typescript
// components/Message.tsx

import type { Message as MessageType } from '@/lib/types';
import ToolCallDisplay from './ToolCallDisplay';

interface MessageProps {
  message: MessageType;
}

export default function Message({ message }: MessageProps) {
  const isUser = message.role === 'user';

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div className={`max-w-[70%] ${isUser ? 'order-2' : 'order-1'}`}>
        {/* Message bubble */}
        <div
          className={`
            rounded-lg px-4 py-2
            ${isUser 
              ? 'bg-blue-500 text-white' 
              : 'bg-white border border-gray-200 text-gray-800'
            }
          `}
        >
          <p className="whitespace-pre-wrap">{message.content}</p>
        </div>

        {/* Tool calls */}
        {message.tool_calls && message.tool_calls.length > 0 && (
          <div className="mt-2">
            <ToolCallDisplay toolCalls={message.tool_calls} />
          </div>
        )}

        {/* Timestamp */}
        <p className={`text-xs text-gray-500 mt-1 ${isUser ? 'text-right' : 'text-left'}`}>
          {message.timestamp.toLocaleTimeString()}
        </p>
      </div>
    </div>
  );
}
```

---

## Message Input Component

```typescript
// components/MessageInput.tsx

'use client';

import { useState, KeyboardEvent } from 'react';

interface MessageInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
}

export default function MessageInput({ onSend, disabled }: MessageInputProps) {
  const [input, setInput] = useState('');

  const handleSend = () => {
    if (!input.trim() || disabled) return;
    onSend(input);
    setInput('');
  };

  const handleKeyPress = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="p-4">
      <div className="flex items-end gap-2">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Type a message... (Shift+Enter for new line)"
          disabled={disabled}
          rows={1}
          className="
            flex-1 resize-none rounded-lg border border-gray-300 px-4 py-2
            focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent
            disabled:bg-gray-100 disabled:cursor-not-allowed
          "
          style={{ minHeight: '44px', maxHeight: '120px' }}
        />
        <button
          onClick={handleSend}
          disabled={disabled || !input.trim()}
          className="
            bg-blue-500 text-white rounded-lg px-6 py-2 font-medium
            hover:bg-blue-600 disabled:bg-gray-300 disabled:cursor-not-allowed
            transition-colors
          "
        >
          Send
        </button>
      </div>
    </div>
  );
}
```

---

## Tool Call Display Component

```typescript
// components/ToolCallDisplay.tsx

import type { ToolCall } from '@/lib/types';

interface ToolCallDisplayProps {
  toolCalls: ToolCall[];
}

export default function ToolCallDisplay({ toolCalls }: ToolCallDisplayProps) {
  return (
    <div className="space-y-2">
      {toolCalls.map((call, index) => (
        <div 
          key={index}
          className="bg-gray-50 border border-gray-200 rounded px-3 py-2 text-sm"
        >
          <div className="flex items-center gap-2">
            <span className="text-blue-600 font-mono">🔧</span>
            <span className="font-medium text-gray-700">{call.tool}</span>
          </div>
          
          {/* Show parameters */}
          {Object.keys(call.parameters).length > 0 && (
            <div className="mt-1 text-gray-600 text-xs">
              {Object.entries(call.parameters).map(([key, value]) => (
                <div key={key}>
                  <span className="font-medium">{key}:</span> {String(value)}
                </div>
              ))}
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
```

---

## Loading Indicator

```typescript
// components/LoadingIndicator.tsx

export default function LoadingIndicator() {
  return (
    <div className="flex items-center gap-2 text-gray-500">
      <div className="flex gap-1">
        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" 
             style={{ animationDelay: '0ms' }} />
        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" 
             style={{ animationDelay: '150ms' }} />
        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" 
             style={{ animationDelay: '300ms' }} />
      </div>
      <span className="text-sm">AI is thinking...</span>
    </div>
  );
}
```

---

## Error Message Component

```typescript
// components/ErrorMessage.tsx

interface ErrorMessageProps {
  message: string;
  onDismiss?: () => void;
}

export default function ErrorMessage({ message, onDismiss }: ErrorMessageProps) {
  return (
    <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
      <div className="flex items-start justify-between">
        <div className="flex items-start gap-3">
          <span className="text-red-500 text-xl">⚠️</span>
          <div>
            <p className="font-medium text-red-800">Error</p>
            <p className="text-sm text-red-700 mt-1">{message}</p>
          </div>
        </div>
        {onDismiss && (
          <button
            onClick={onDismiss}
            className="text-red-500 hover:text-red-700"
          >
            ✕
          </button>
        )}
      </div>
    </div>
  );
}
```

---

## Main Page

```typescript
// app/page.tsx

'use client';

import { useState, useEffect } from 'react';
import Chat from '@/components/Chat';
import { useAuth } from '@/lib/auth';

export default function Home() {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="h-screen flex items-center justify-center">
        <p>Loading...</p>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="h-screen flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold mb-4">Please Log In</h1>
          <button 
            onClick={() => window.location.href = '/login'}
            className="bg-blue-500 text-white px-6 py-2 rounded"
          >
            Login
          </button>
        </div>
      </div>
    );
  }

  return (
    <main className="h-screen">
      <Chat userId={user.id} />
    </main>
  );
}
```

---

## Authentication Hook

```typescript
// lib/auth.ts

import { useState, useEffect } from 'react';
import type { User } from './types';

export function useAuth() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    checkAuth();
  }, []);

  async function checkAuth() {
    try {
      const token = localStorage.getItem('auth_token');
      if (!token) {
        setLoading(false);
        return;
      }

      // Verify token with backend
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/auth/verify`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (response.ok) {
        const userData = await response.json();
        setUser(userData);
      } else {
        localStorage.removeItem('auth_token');
      }
    } catch (error) {
      console.error('Auth check failed:', error);
    } finally {
      setLoading(false);
    }
  }

  async function logout() {
    localStorage.removeItem('auth_token');
    setUser(null);
    window.location.href = '/login';
  }

  return { user, loading, logout };
}
```

---

## Responsive Design

```typescript
// Make chat work on mobile

// components/Chat.tsx - add responsive classes
<div className="
  flex flex-col h-full
  sm:max-w-2xl sm:mx-auto
  md:max-w-4xl
  lg:max-w-6xl
">
  {/* Content */}
</div>

// components/Message.tsx - adjust max width
<div className={`
  max-w-[85%] sm:max-w-[70%]
  ${isUser ? 'ml-auto' : 'mr-auto'}
`}>
```

---

## Testing

```typescript
// __tests__/Chat.test.tsx

import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import Chat from '@/components/Chat';
import { sendMessage } from '@/lib/api';

jest.mock('@/lib/api');

describe('Chat Component', () => {
  it('sends message when user submits', async () => {
    const mockSendMessage = sendMessage as jest.MockedFunction<typeof sendMessage>;
    mockSendMessage.mockResolvedValue({
      conversation_id: 1,
      response: 'Task added!',
      tool_calls: []
    });

    render(<Chat userId="test-user" />);

    const input = screen.getByPlaceholderText(/type a message/i);
    const sendButton = screen.getByText(/send/i);

    fireEvent.change(input, { target: { value: 'Add a task' } });
    fireEvent.click(sendButton);

    await waitFor(() => {
      expect(mockSendMessage).toHaveBeenCalledWith('test-user', {
        conversation_id: null,
        message: 'Add a task'
      });
    });

    expect(screen.getByText('Task added!')).toBeInTheDocument();
  });
});
```

---

## Deployment

### Vercel Deployment

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
vercel

# Production deployment
vercel --prod
```

### Environment Variables in Vercel

1. Go to Project Settings
2. Add Environment Variables:
   - `NEXT_PUBLIC_API_URL`
   - `NEXT_PUBLIC_OPENAI_DOMAIN_KEY`
3. Redeploy

---

## Best Practices

### 1. Optimistic Updates

```typescript
// Add message immediately, remove on error
setMessages(prev => [...prev, userMessage]);

try {
  await sendMessage(userId, request);
} catch (error) {
  // Remove optimistic message
  setMessages(prev => prev.slice(0, -1));
}
```

### 2. Error Handling

```typescript
try {
  const response = await sendMessage(userId, request);
} catch (error) {
  if (error.status === 401) {
    // Redirect to login
    window.location.href = '/login';
  } else if (error.status === 429) {
    setError('Rate limit exceeded. Please wait.');
  } else {
    setError('Failed to send message. Please try again.');
  }
}
```

### 3. Loading States

```typescript
// Show loading in input
<button disabled={loading}>
  {loading ? 'Sending...' : 'Send'}
</button>

// Show typing indicator
{loading && <LoadingIndicator />}
```

### 4. Auto-scroll

```typescript
const bottomRef = useRef<HTMLDivElement>(null);

useEffect(() => {
  bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
}, [messages]);
```

---

**Remember**: Great chat UIs are responsive, provide feedback, and handle errors gracefully!
