// frontend/src/app/(main)/chat/page.tsx
"use client";

import React, { useState, useEffect, useRef } from 'react';
import { useAuth } from '@/lib/auth_context'; // Assuming an auth context for user info
import { chatSendMessage, fetchConversationMessages, MessageRead } from '@/lib/api'; // Import MessageRead
import ChatInput from '@/components/chat/ChatInput';
import MessageBubble from '@/components/chat/MessageBubble';

interface Message {
  id: number;
  conversation_id: number;
  role: 'user' | 'assistant';
  content: string;
  created_at: Date;
}

export default function ChatPage() {
  const { user, token } = useAuth(); // Get user and token from auth context
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [currentConversationId, setCurrentConversationId] = useState<number | undefined>(undefined);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Scroll to bottom on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // Load conversation history on initial render or user change
  useEffect(() => {
    const loadConversationHistory = async () => {
      if (user?.id && token && currentConversationId) {
        try {
          // For now, assume currentConversationId is either passed via URL or stored
          // In a more complete app, you'd manage multiple conversations and selection
          const history = await fetchConversationMessages(user.id, currentConversationId, token);
          const formattedHistory: Message[] = history.map(msg => ({
            ...msg,
            created_at: new Date(msg.created_at),
          }));
          setMessages(formattedHistory);
        } catch (error) {
          console.error('Failed to load conversation history:', error);
          // Handle error, e.g., show a toast
        }
      } else if (user?.id && token && !currentConversationId && messages.length === 0) {
        // Option to automatically start a new conversation or fetch latest
        // For simplicity, we'll keep `messages` empty if no `currentConversationId`
      }
    };
    loadConversationHistory();
  }, [user, token, currentConversationId]);


  const handleSendMessage = async (text: string) => {
    if (!user?.id || !token) {
      // Redirect to login or show error
      console.error('User not authenticated');
      return;
    }

    const newMessage: Message = {
      id: messages.length + 1, // Temporary ID, will be replaced by backend's
      conversation_id: currentConversationId || 0, // Temporary, will be replaced by backend
      role: 'user',
      content: text,
      created_at: new Date(),
    };

    setMessages((prevMessages) => [...prevMessages, newMessage]);
    setIsLoading(true);

    try {
      const response = await chatSendMessage(user.id, currentConversationId, text, token);
      
      // Update conversation ID if it's a new conversation
      if (!currentConversationId && response.conversation_id) {
        setCurrentConversationId(response.conversation_id);
      }

      const aiMessage: Message = {
        id: messages.length + 2, // Temporary ID, will be replaced by backend's
        conversation_id: response.conversation_id || currentConversationId || 0,
        role: 'assistant',
        content: response.response,
        created_at: new Date(),
      };
      setMessages((prevMessages) => [...prevMessages, aiMessage]);

      // Handle tool calls if any - could show a notification or specific UI
      if (response.tool_calls && response.tool_calls.length > 0) {
        console.log('AI made tool calls:', response.tool_calls);
        // Optionally add a message to the chat about tool execution
      }

    } catch (error) {
      console.error('Failed to send message:', error);
      // Display error message to user
      // Create a dedicated error message bubble or toast
      setMessages((prevMessages) => [...prevMessages, {
        id: messages.length + 2,
        conversation_id: currentConversationId || 0,
        role: 'assistant',
        content: `Error: ${error instanceof Error ? error.message : 'Unknown error occurred.'}`,
        created_at: new Date(),
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full bg-gray-50">
      <header className="w-full bg-white shadow-md p-4 flex items-center justify-between z-10">
        <h1 className="text-xl font-semibold text-gray-800">AI Chatbot</h1>
        {/* New Conversation Button, Conversation List Sidebar (optional) could go here */}
      </header>
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && (
          <div className="text-center text-gray-500 mt-10">
            Start a conversation! Type "Add task to buy groceries"
          </div>
        )}
        {messages.map((msg) => (
          <MessageBubble key={msg.id} message={msg} />
        ))}
        {isLoading && (
          <div className="flex justify-center">
            <span className="text-gray-500">AI is typing...</span>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>
      <div className="sticky bottom-0 bg-white p-4 border-t border-gray-200">
        <ChatInput onSendMessage={handleSendMessage} isLoading={isLoading} />
      </div>
    </div>
  );
}