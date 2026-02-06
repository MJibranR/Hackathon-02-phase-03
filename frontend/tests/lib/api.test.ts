// frontend/tests/lib/api.test.ts
import { chatSendMessage } from '../../src/lib/api';

// Mock the global fetch function
global.fetch = jest.fn();

describe('chatSendMessage', () => {
  const mockUserId = 'testuser123';
  const mockConversationId = 1;
  const mockMessage = 'Hello AI';
  const mockToken = 'mock-jwt-token';

  beforeEach(() => {
    // Reset the mock before each test
    (fetch as jest.Mock).mockClear();
  });

  it('should send a message and return the chatbot response', async () => {
    const mockResponse = {
      conversation_id: 1,
      response: 'Hi there! How can I help?',
      tool_calls: [],
    };

    (fetch as jest.Mock).mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    const result = await chatSendMessage(mockUserId, mockConversationId, mockMessage, mockToken);

    expect(fetch).toHaveBeenCalledTimes(1);
    expect(fetch).toHaveBeenCalledWith(
      `${process.env.NEXT_PUBLIC_API_URL}/api/${mockUserId}/chat`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${mockToken}`,
        },
        body: JSON.stringify({
          conversation_id: mockConversationId,
          message: mockMessage,
        }),
      }
    );
    expect(result).toEqual(mockResponse);
  });

  it('should handle API errors', async () => {
    const mockError = { code: 'SERVER_ERROR', message: 'Internal Server Error' };
    (fetch as jest.Mock).mockResolvedValueOnce({
      ok: false,
      json: async () => mockError,
      status: 500,
    });

    await expect(chatSendMessage(mockUserId, mockConversationId, mockMessage, mockToken)).rejects.toThrow(
      'Failed to send chat message: Internal Server Error'
    );
  });

  it('should handle network errors', async () => {
    (fetch as jest.Mock).mockRejectedValueOnce(new TypeError('Network request failed'));

    await expect(chatSendMessage(mockUserId, mockConversationId, mockMessage, mockToken)).rejects.toThrow(
      'Network request failed'
    );
  });

  it('should send a message without conversation_id if not provided', async () => {
    const mockResponse = {
      conversation_id: 2,
      response: 'Starting a new conversation.',
      tool_calls: [],
    };

    (fetch as jest.Mock).mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    await chatSendMessage(mockUserId, undefined, mockMessage, mockToken);

    expect(fetch).toHaveBeenCalledWith(
      `${process.env.NEXT_PUBLIC_API_URL}/api/${mockUserId}/chat`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${mockToken}`,
        },
        body: JSON.stringify({
          message: mockMessage,
        }),
      }
    );
  });
});
