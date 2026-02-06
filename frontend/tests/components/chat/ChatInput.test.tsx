// frontend/tests/components/chat/ChatInput.test.tsx
import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import ChatInput from '../../../src/components/chat/ChatInput'; // Adjust path as needed

describe('ChatInput', () => {
  const mockOnSendMessage = jest.fn();

  beforeEach(() => {
    mockOnSendMessage.mockClear();
  });

  it('renders input field and send button', () => {
    render(<ChatInput onSendMessage={mockOnSendMessage} isLoading={false} />);
    expect(screen.getByPlaceholderText('Type your message...')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /send/i })).toBeInTheDocument();
  });

  it('updates input value on change', () => {
    render(<ChatInput onSendMessage={mockOnSendMessage} isLoading={false} />);
    const inputElement = screen.getByPlaceholderText('Type your message...');
    fireEvent.change(inputElement, { target: { value: 'Test message' } });
    expect(inputElement).toHaveValue('Test message');
  });

  it('calls onSendMessage with message when send button is clicked', () => {
    render(<ChatInput onSendMessage={mockOnSendMessage} isLoading={false} />);
    const inputElement = screen.getByPlaceholderText('Type your message...');
    fireEvent.change(inputElement, { target: { value: 'Test message' } });
    fireEvent.click(screen.getByRole('button', { name: /send/i }));
    expect(mockOnSendMessage).toHaveBeenCalledTimes(1);
    expect(mockOnSendMessage).toHaveBeenCalledWith('Test message');
    expect(inputElement).toHaveValue(''); // Input should clear after sending
  });

  it('calls onSendMessage with message when Enter key is pressed', () => {
    render(<ChatInput onSendMessage={mockOnSendMessage} isLoading={false} />);
    const inputElement = screen.getByPlaceholderText('Type your message...');
    fireEvent.change(inputElement, { target: { value: 'Another message' } });
    fireEvent.keyDown(inputElement, { key: 'Enter', code: 'Enter' });
    expect(mockOnSendMessage).toHaveBeenCalledTimes(1);
    expect(mockOnSendMessage).toHaveBeenCalledWith('Another message');
    expect(inputElement).toHaveValue('');
  });

  it('does not call onSendMessage if input is empty', () => {
    render(<ChatInput onSendMessage={mockOnSendMessage} isLoading={false} />);
    fireEvent.click(screen.getByRole('button', { name: /send/i }));
    expect(mockOnSendMessage).not.toHaveBeenCalled();
  });

  it('disables input and button when isLoading is true', () => {
    render(<ChatInput onSendMessage={mockOnSendMessage} isLoading={true} />);
    expect(screen.getByPlaceholderText('Type your message...')).toBeDisabled();
    expect(screen.getByRole('button', { name: /send/i })).toBeDisabled();
  });

  it('shows loading indicator when isLoading is true (if implemented in component)', () => {
    // This test assumes the ChatInput component visually indicates loading
    // e.g., by changing button text or showing a spinner.
    // For now, we'll just check for disabled state.
    render(<ChatInput onSendMessage={mockOnSendMessage} isLoading={true} />);
    expect(screen.getByRole('button', { name: /send/i })).toHaveTextContent(/sending.../i); // Example: button text changes
  });
});
