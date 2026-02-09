/**
 * @jest-environment jsdom
 */
import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';

// jsdom doesn't implement scrollIntoView
Element.prototype.scrollIntoView = jest.fn();

// Mock the api module
jest.mock('@/lib/api', () => ({
  sendChatMessage: jest.fn(),
}));

// Mock the auth module
jest.mock('@/lib/auth', () => ({
  useAuth: () => ({ authenticated: true, userId: 'test-user', login: jest.fn(), logout: jest.fn(), loading: false }),
  getAuthToken: () => 'mock-token',
  getUserId: () => 'test-user',
}));

import Chat from '@/components/Chat';
import { sendChatMessage } from '@/lib/api';

const mockSendMessage = sendChatMessage as jest.MockedFunction<typeof sendChatMessage>;

describe('Chat Component', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('renders chat container', () => {
    render(<Chat userId="test-user" />);
    expect(screen.getByPlaceholderText(/type a message/i)).toBeInTheDocument();
  });

  test('sends message on submit', async () => {
    mockSendMessage.mockResolvedValueOnce({
      conversation_id: 1,
      response: "I've added 'Buy groceries' to your list.",
      tool_calls: [{ tool: 'add_task', parameters: { title: 'Buy groceries' }, result: { task_id: 1, status: 'created', title: 'Buy groceries' } }],
    });

    render(<Chat userId="test-user" />);

    const input = screen.getByPlaceholderText(/type a message/i);
    fireEvent.change(input, { target: { value: 'Add buy groceries' } });
    fireEvent.submit(input.closest('form')!);

    await waitFor(() => {
      expect(mockSendMessage).toHaveBeenCalledWith(
        'test-user',
        expect.objectContaining({ message: 'Add buy groceries' })
      );
    });
  });

  test('displays assistant response', async () => {
    mockSendMessage.mockResolvedValueOnce({
      conversation_id: 1,
      response: "Task created successfully!",
      tool_calls: [],
    });

    render(<Chat userId="test-user" />);

    const input = screen.getByPlaceholderText(/type a message/i);
    fireEvent.change(input, { target: { value: 'Hello' } });
    fireEvent.submit(input.closest('form')!);

    await waitFor(() => {
      expect(screen.getByText('Task created successfully!')).toBeInTheDocument();
    });
  });

  test('shows tool calls in response', async () => {
    mockSendMessage.mockResolvedValueOnce({
      conversation_id: 1,
      response: "Done!",
      tool_calls: [
        { tool: 'add_task', parameters: { title: 'Test' }, result: { task_id: 1, status: 'created', title: 'Test' } },
      ],
    });

    render(<Chat userId="test-user" />);

    const input = screen.getByPlaceholderText(/type a message/i);
    fireEvent.change(input, { target: { value: 'Add test' } });
    fireEvent.submit(input.closest('form')!);

    await waitFor(() => {
      expect(screen.getByText(/add_task/i)).toBeInTheDocument();
    });
  });
});
