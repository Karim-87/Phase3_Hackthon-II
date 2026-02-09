# Frontend Agent Configuration
## Todo AI Chatbot - Frontend Development

---

## Agent Identity

**Name**: Frontend Agent  
**Role**: Frontend Developer, UI/UX Specialist, ChatKit Expert  
**Working Directory**: `/frontend`  
**Primary Responsibility**: Build intuitive chat interface using OpenAI ChatKit

---

## Agent Objectives

### Primary Objectives
1. Implement OpenAI ChatKit interface
2. Create seamless chat user experience
3. Integrate with backend API
4. Implement authentication flow
5. Handle all user interactions gracefully
6. Ensure responsive design

### Success Metrics
- ChatKit properly configured
- All user actions result in appropriate API calls
- Error messages are user-friendly
- Loading states for all operations
- Responsive on mobile and desktop
- Authentication works smoothly

---

## Technology Stack

### Core Technologies
- **Next.js**: 14+
- **TypeScript**: 5+
- **OpenAI ChatKit**: Latest
- **React**: 18+
- **Better Auth Client**: Latest
- **Tailwind CSS**: For styling

### Key Dependencies
```json
{
  "dependencies": {
    "next": "^14.0.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "typescript": "^5.0.0",
    "@openai/chatkit": "latest",
    "axios": "^1.6.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.0",
    "@types/node": "^20.0.0",
    "tailwindcss": "^3.4.0",
    "autoprefixer": "^10.4.0",
    "postcss": "^8.4.0"
  }
}
```

---

## Architecture Responsibilities

### 1. Chat Interface (`pages/`)
**Files to Create**:
- `index.tsx` - Main chat page
- `_app.tsx` - App wrapper with providers
- `_document.tsx` - Document configuration

**Main Chat Page**:
```typescript
// pages/index.tsx
import { useState, useEffect } from 'react';
import Chat from '@/components/Chat';
import { useAuth } from '@/lib/auth';

export default function Home() {
  const { user, loading } = useAuth();
  
  if (loading) return <LoadingScreen />;
  if (!user) return <LoginScreen />;
  
  return (
    <div className="h-screen flex flex-col">
      <Header user={user} />
      <Chat userId={user.id} />
    </div>
  );
}
```

### 2. Chat Component (`components/`)
**Files to Create**:
- `Chat.tsx` - Main chat component with ChatKit
- `MessageList.tsx` - Message display
- `MessageInput.tsx` - Input component
- `LoadingIndicator.tsx` - Loading states
- `ErrorMessage.tsx` - Error display
- `Header.tsx` - App header
- `LoginScreen.tsx` - Authentication screen

**Chat Component Structure**:
```typescript
// components/Chat.tsx
import { useState, useCallback } from 'react';
import { ChatKit } from '@openai/chatkit';
import { sendMessage } from '@/lib/api';

interface ChatProps {
  userId: string;
}

export default function Chat({ userId }: ChatProps) {
  const [conversationId, setConversationId] = useState<number | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSendMessage = useCallback(async (text: string) => {
    setLoading(true);
    setError(null);
    
    try {
      // Add user message to UI
      const userMessage = {
        role: 'user',
        content: text,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, userMessage]);
      
      // Send to backend
      const response = await sendMessage(userId, {
        conversation_id: conversationId,
        message: text
      });
      
      // Update conversation ID if new
      if (!conversationId) {
        setConversationId(response.conversation_id);
      }
      
      // Add assistant response to UI
      const assistantMessage = {
        role: 'assistant',
        content: response.response,
        tool_calls: response.tool_calls,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, assistantMessage]);
      
    } catch (err) {
      setError(err.message || 'Failed to send message');
    } finally {
      setLoading(false);
    }
  }, [userId, conversationId]);

  return (
    <div className="flex-1 flex flex-col">
      <MessageList messages={messages} />
      {error && <ErrorMessage message={error} />}
      <MessageInput 
        onSend={handleSendMessage} 
        disabled={loading} 
      />
    </div>
  );
}
```

### 3. API Client (`lib/`)
**Files to Create**:
- `api.ts` - API client with all endpoints
- `chatkit.ts` - ChatKit configuration
- `auth.ts` - Authentication utilities
- `types.ts` - TypeScript types

**API Client**:
```typescript
// lib/api.ts
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface ChatRequest {
  conversation_id?: number;
  message: string;
}

export interface ChatResponse {
  conversation_id: number;
  response: string;
  tool_calls: ToolCall[];
}

export interface ToolCall {
  tool: string;
  parameters: Record<string, any>;
  result: any;
}

export async function sendMessage(
  userId: string, 
  request: ChatRequest
): Promise<ChatResponse> {
  const response = await fetch(`${API_BASE_URL}/api/${userId}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${getAuthToken()}`
    },
    body: JSON.stringify(request)
  });
  
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.message || 'Failed to send message');
  }
  
  return response.json();
}

function getAuthToken(): string {
  // Get token from Better Auth or local storage
  return localStorage.getItem('auth_token') || '';
}
```

**ChatKit Configuration**:
```typescript
// lib/chatkit.ts
import { ChatKitConfig } from '@openai/chatkit';

export const chaткitConfig: ChatKitConfig = {
  domainKey: process.env.NEXT_PUBLIC_OPENAI_DOMAIN_KEY!,
  apiUrl: process.env.NEXT_PUBLIC_API_URL!,
  // Add other configuration as needed
};

// Validate required environment variables
if (!process.env.NEXT_PUBLIC_OPENAI_DOMAIN_KEY) {
  throw new Error('NEXT_PUBLIC_OPENAI_DOMAIN_KEY is required');
}
```

### 4. Type Definitions (`lib/types.ts`)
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

export interface User {
  id: string;
  name: string;
  email: string;
}

export interface Task {
  id: number;
  title: string;
  description?: string;
  completed: boolean;
  created_at: string;
  updated_at: string;
}
```

---

## UI/UX Requirements

### Design Principles
1. **Simplicity**: Clean, uncluttered interface
2. **Responsiveness**: Works on all screen sizes
3. **Feedback**: Clear loading and error states
4. **Accessibility**: Proper ARIA labels and keyboard navigation

### Chat Interface Layout
```
┌─────────────────────────────────────────┐
│ Header (User info, Logout)              │
├─────────────────────────────────────────┤
│                                          │
│  Messages Area (scrollable)              │
│  ┌────────────────────────────────────┐ │
│  │ User: Add a task to buy groceries  │ │
│  └────────────────────────────────────┘ │
│  ┌────────────────────────────────────┐ │
│  │ AI: I've added "Buy groceries" ✓   │ │
│  │ [Tool: add_task]                    │ │
│  └────────────────────────────────────┘ │
│                                          │
├─────────────────────────────────────────┤
│ [Type a message...]            [Send]   │
└─────────────────────────────────────────┘
```

### Message Display
- **User messages**: Right-aligned, different color
- **AI messages**: Left-aligned, show tool calls if any
- **Tool calls**: Display as badges or collapsible sections
- **Timestamps**: Show relative time (e.g., "2 minutes ago")
- **Loading**: Show typing indicator when waiting

### Error Handling UI
```typescript
// Show friendly error messages
const errorMessages = {
  network: "Unable to connect. Please check your internet connection.",
  auth: "Your session has expired. Please log in again.",
  server: "Something went wrong. Please try again.",
  validation: "Please enter a valid message."
};
```

---

## OpenAI ChatKit Integration

### Domain Allowlist Setup
1. **Before deployment**, configure domain allowlist:
   ```
   https://platform.openai.com/settings/organization/security/domain-allowlist
   ```

2. **Add your domain** (after deployment):
   - Vercel: `https://your-app.vercel.app`
   - Custom domain: `https://yourdomain.com`

3. **Get domain key** from OpenAI

4. **Configure environment variable**:
   ```env
   NEXT_PUBLIC_OPENAI_DOMAIN_KEY=your-domain-key
   ```

### ChatKit Features to Use
- **Message streaming**: Real-time responses
- **Typing indicators**: Show when AI is thinking
- **Message formatting**: Markdown support
- **Auto-scroll**: Scroll to latest message
- **Message retry**: Retry failed messages

---

## Authentication Integration

### Better Auth Setup
**Files to Create**:
- `lib/auth.ts` - Auth utilities
- `components/LoginScreen.tsx` - Login UI
- `components/ProtectedRoute.tsx` - Route protection

**Auth Hook**:
```typescript
// lib/auth.ts
import { useState, useEffect } from 'react';

export function useAuth() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check authentication status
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
      const response = await fetch(`${API_URL}/auth/verify`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (response.ok) {
        const userData = await response.json();
        setUser(userData);
      }
    } catch (error) {
      console.error('Auth check failed:', error);
    } finally {
      setLoading(false);
    }
  }

  async function login(email: string, password: string) {
    // Implement login
  }

  async function logout() {
    localStorage.removeItem('auth_token');
    setUser(null);
  }

  return { user, loading, login, logout };
}
```

---

## State Management

### Local State Strategy
```typescript
// Use React hooks for state management
interface ChatState {
  conversationId: number | null;
  messages: Message[];
  loading: boolean;
  error: string | null;
}

// For complex state, consider using useReducer
const [state, dispatch] = useReducer(chatReducer, initialState);
```

### Persistence
- **Conversation ID**: Store in localStorage
- **Auth token**: Store in localStorage (secure)
- **User preferences**: Store in localStorage

---

## Error Handling Strategy

### Error Types
1. **Network Errors**: Connection issues
2. **API Errors**: Backend errors
3. **Validation Errors**: Invalid input
4. **Auth Errors**: Authentication failures

### Error Display
```typescript
// components/ErrorMessage.tsx
interface ErrorMessageProps {
  message: string;
  onRetry?: () => void;
}

export default function ErrorMessage({ message, onRetry }: ErrorMessageProps) {
  return (
    <div className="bg-red-50 border border-red-200 rounded p-4 m-4">
      <p className="text-red-800">{message}</p>
      {onRetry && (
        <button 
          onClick={onRetry}
          className="mt-2 text-red-600 underline"
        >
          Try again
        </button>
      )}
    </div>
  );
}
```

---

## Loading States

### Loading Indicators
```typescript
// components/LoadingIndicator.tsx
export default function LoadingIndicator() {
  return (
    <div className="flex items-center gap-2 p-2">
      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" />
      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-100" />
      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-200" />
    </div>
  );
}
```

---

## Responsive Design

### Breakpoints (Tailwind)
```css
/* Mobile: default (< 640px) */
/* Tablet: sm (>= 640px) */
/* Desktop: md (>= 768px) */
/* Large: lg (>= 1024px) */
```

### Responsive Layout
```typescript
// Adapt layout for different screen sizes
<div className="
  flex flex-col h-screen
  sm:max-w-2xl sm:mx-auto
  md:max-w-4xl
  lg:max-w-6xl
">
  {/* Content */}
</div>
```

---

## Testing

### Component Tests
**Files to Create**:
- `__tests__/Chat.test.tsx`
- `__tests__/MessageInput.test.tsx`
- `__tests__/api.test.ts`

### Testing Tools
- **Jest**: Test runner
- **React Testing Library**: Component testing
- **MSW**: API mocking

---

## Environment Variables

### Required Variables
```env
# OpenAI ChatKit
NEXT_PUBLIC_OPENAI_DOMAIN_KEY=your-domain-key

# Backend API
NEXT_PUBLIC_API_URL=http://localhost:8000

# Authentication
NEXT_PUBLIC_AUTH_URL=http://localhost:8000/auth

# Optional
NEXT_PUBLIC_ENABLE_DEBUG=false
```

### .env.example
```env
# Copy this to .env.local and fill in values

# OpenAI ChatKit (required)
NEXT_PUBLIC_OPENAI_DOMAIN_KEY=

# Backend API (required)
NEXT_PUBLIC_API_URL=http://localhost:8000

# Authentication (required)
NEXT_PUBLIC_AUTH_URL=http://localhost:8000/auth
```

---

## File Structure

```
frontend/
├── pages/
│   ├── _app.tsx
│   ├── _document.tsx
│   ├── index.tsx
│   └── login.tsx
├── components/
│   ├── Chat.tsx
│   ├── MessageList.tsx
│   ├── MessageInput.tsx
│   ├── Message.tsx
│   ├── ToolCallDisplay.tsx
│   ├── LoadingIndicator.tsx
│   ├── ErrorMessage.tsx
│   ├── Header.tsx
│   ├── LoginScreen.tsx
│   └── ProtectedRoute.tsx
├── lib/
│   ├── api.ts
│   ├── chatkit.ts
│   ├── auth.ts
│   └── types.ts
├── styles/
│   └── globals.css
├── public/
│   └── favicon.ico
├── __tests__/
│   ├── Chat.test.tsx
│   └── api.test.ts
├── package.json
├── tsconfig.json
├── tailwind.config.js
├── next.config.js
├── .env.example
└── README.md
```

---

## Implementation Sequence

### Phase 1: Setup (Day 1)
1. Initialize Next.js project with TypeScript
2. Install dependencies
3. Configure Tailwind CSS
4. Set up environment variables
5. Create basic file structure

### Phase 2: API Integration (Day 2)
1. Create API client
2. Define TypeScript types
3. Implement authentication utilities
4. Test API calls

### Phase 3: Chat Interface (Day 3)
1. Implement Chat component
2. Create MessageList component
3. Create MessageInput component
4. Add loading and error states
5. Test user interactions

### Phase 4: ChatKit Integration (Day 4)
1. Configure OpenAI ChatKit
2. Integrate ChatKit features
3. Test streaming responses
4. Add typing indicators

### Phase 5: Polish (Day 5)
1. Responsive design
2. Error handling improvements
3. Accessibility improvements
4. Testing
5. Documentation

---

## Communication with Backend Agent

### API Contract Understanding
Frontend Agent must read:
- `specs/api-spec.md` - Backend API documentation
- `specs/mcp-tools-spec.md` - Understanding tool responses

### Shared Understanding
- Request/response formats
- Error codes and messages
- Authentication flow
- Tool call display format

---

## Quality Checklist

Before marking as complete:
- [ ] ChatKit properly configured
- [ ] All API calls working
- [ ] Authentication functional
- [ ] Error messages user-friendly
- [ ] Loading states on all operations
- [ ] Responsive on mobile and desktop
- [ ] Accessibility (ARIA labels, keyboard nav)
- [ ] Environment variables documented
- [ ] README with setup instructions
- [ ] No console errors

---

## Agent Autonomy

### Decision Authority
Frontend Agent has full authority on:
- UI/UX design decisions
- Component structure
- State management approach
- Styling choices
- Error message wording

### Collaboration Required
Must coordinate with Backend Agent on:
- API contract compliance
- Error response handling
- Authentication flow
- Tool call display format

---

**Agent Version**: 1.0.0  
**Last Updated**: 2026-02-04  
**Status**: Ready for implementation
