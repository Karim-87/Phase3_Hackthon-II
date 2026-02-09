/**
 * @jest-environment jsdom
 */
import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import '@testing-library/jest-dom';
import ErrorMessage from '@/components/ErrorMessage';

describe('ErrorMessage', () => {
  test('renders error banner with message', () => {
    render(<ErrorMessage message="Something went wrong" onDismiss={jest.fn()} />);
    expect(screen.getByText('Something went wrong')).toBeInTheDocument();
  });

  test('retry button calls handler', () => {
    const onRetry = jest.fn();
    render(
      <ErrorMessage
        message="Failed to send"
        onRetry={onRetry}
        onDismiss={jest.fn()}
      />
    );
    fireEvent.click(screen.getByText(/retry/i));
    expect(onRetry).toHaveBeenCalledTimes(1);
  });

  test('dismiss button calls handler', () => {
    const onDismiss = jest.fn();
    render(<ErrorMessage message="Error" onDismiss={onDismiss} />);
    fireEvent.click(screen.getByText(/dismiss/i));
    expect(onDismiss).toHaveBeenCalledTimes(1);
  });
});
