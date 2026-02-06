// frontend/tests/components/chat/MessageBubble.test.tsx
import React from 'react';
import { render, screen } from '@testing-library/react';
import MessageBubble from '../../../src/components/chat/MessageBubble'; // Adjust path as needed

describe('MessageBubble', () => {
  const mockTimestamp = new Date('2026-02-05T10:00:00Z');

  it('renders user message correctly', () => {
    render(
      <MessageBubble
        message={{
          id: 1,
          conversation_id: 1,
          role: 'user',
          content: 'Hello from user',
          created_at: mockTimestamp,
        }}
      />
    );
    const messageContent = screen.getByText('Hello from user');
    expect(messageContent).toBeInTheDocument();
    expect(messageContent.closest('div')).toHaveClass('bg-blue-500'); // Assuming blue background for user
    expect(screen.getByText('10:00 AM')).toBeInTheDocument();
  });

  it('renders assistant message correctly', () => {
    render(
      <MessageBubble
        message={{
          id: 2,
          conversation_id: 1,
          role: 'assistant',
          content: 'Hello from AI',
          created_at: mockTimestamp,
        }}
      />
    );
    const messageContent = screen.getByText('Hello from AI');
    expect(messageContent).toBeInTheDocument();
    expect(messageContent.closest('div')).toHaveClass('bg-gray-200'); // Assuming gray background for AI
    expect(screen.getByText('10:00 AM')).toBeInTheDocument();
  });

  it('displays correct time format', () => {
    const customTime = new Date('2026-02-05T14:35:00Z');
    render(
      <MessageBubble
        message={{
          id: 3,
          conversation_id: 1,
          role: 'user',
          content: 'Time check',
          created_at: customTime,
        }}
      />
    );
    expect(screen.getByText('02:35 PM')).toBeInTheDocument();
  });
});
