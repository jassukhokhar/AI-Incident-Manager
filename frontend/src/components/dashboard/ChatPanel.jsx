import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { MessageSquare, X, Send, Bot, User, Loader2 } from 'lucide-react';
import { useLocation } from 'react-router-dom';
import { getChatHistory, sendChatMessage } from '../../api';

export default function ChatPanel() {
  const [isOpen, setIsOpen] = useState(false);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  
  const [messages, setMessages] = useState([]);
  const messagesEndRef = useRef(null);

  // 1. Extract Incident ID from the URL (if on detail page)
  const location = useLocation();
  const match = location.pathname.match(/\/incidents\/(\d+)/);
  const incidentId = match ? parseInt(match[1]) : null;

  // 2. Fetch Chat History when opened or ID changes
  useEffect(() => {
    if (incidentId && isOpen) {
      getChatHistory(incidentId).then(history => {
        if (history.length === 0) {
          setMessages([{ id: 'welcome', sender: 'bot', content: 'Hi! I have analyzed this incident. Ask me anything about the root cause or the recommended fix.' }]);
        } else {
          setMessages(history);
        }
      }).catch(err => console.error("Failed to load chat", err));
    }
  }, [incidentId, isOpen]);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim() || !incidentId) return;

    // 1. Add User Message Locally
    const userText = input;
    const tempId = Date.now();
    setMessages(prev => [...prev, { id: tempId, sender: 'user', content: userText }]);
    setInput('');
    setIsTyping(true);

    try {
      // 2. Call Real API
      const aiResponse = await sendChatMessage(incidentId, userText);
      setMessages(prev => [...prev, aiResponse]);
    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, { id: Date.now(), sender: 'bot', content: 'Sorry, I encountered an error. Please try again.' }]);
    } finally {
      setIsTyping(false);
    }
  };

  // If we aren't on an incident page, completely hide the chat button!
  if (!incidentId) return null;

  return (
    <>
      {/* Floating Action Button to open chat */}
      <AnimatePresence>
        {!isOpen && (
          <motion.button
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            exit={{ scale: 0 }}
            onClick={() => setIsOpen(true)}
            className="fixed bottom-8 right-8 w-14 h-14 bg-brand-900 text-white rounded-full shadow-2xl flex items-center justify-center hover:bg-brand-600 transition-colors z-50"
          >
            <MessageSquare size={24} />
          </motion.button>
        )}
      </AnimatePresence>

      {/* The Chat Window */}
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, y: 50, scale: 0.9 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 50, scale: 0.9 }}
            className="fixed bottom-8 right-8 w-96 h-[500px] bg-white rounded-2xl shadow-2xl border border-brand-100 flex flex-col z-50 overflow-hidden"
          >
            {/* Chat Header */}
            <div className="bg-brand-950 text-white p-4 flex items-center justify-between shrink-0">
              <div className="flex items-center gap-2">
                <Bot size={20} className="text-brand-500" />
                <h3 className="font-bold">Incident AI Assistant</h3>
              </div>
              <button 
                onClick={() => setIsOpen(false)}
                className="text-brand-500 hover:text-white transition-colors"
              >
                <X size={20} />
              </button>
            </div>

            {/* Chat Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-brand-50/50">
              {messages.map((msg) => (
                <div key={msg.id} className={`flex ${msg.sender === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div className={`flex gap-3 max-w-[85%] ${msg.sender === 'user' ? 'flex-row-reverse' : 'flex-row'}`}>
                    <div className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 ${
                      msg.sender === 'user' ? 'bg-brand-900 text-white' : 'bg-brand-100 text-brand-900'
                    }`}>
                      {msg.sender === 'user' ? <User size={16} /> : <Bot size={16} />}
                    </div>
                    <div className={`p-3 rounded-2xl text-sm ${
                      msg.sender === 'user' 
                        ? 'bg-brand-900 text-white rounded-tr-none' 
                        : 'bg-white border border-brand-100 text-brand-900 rounded-tl-none shadow-sm'
                    }`}>
                      {msg.content}
                    </div>
                  </div>
                </div>
              ))}
              
              {/* Typing Indicator */}
              {isTyping && (
                <div className="flex justify-start">
                  <div className="flex gap-3 max-w-[85%]">
                    <div className="w-8 h-8 rounded-full bg-brand-100 text-brand-900 flex items-center justify-center shrink-0">
                      <Bot size={16} />
                    </div>
                    <div className="p-3 rounded-2xl bg-white border border-brand-100 text-brand-900 rounded-tl-none shadow-sm flex items-center gap-2">
                      <Loader2 size={14} className="animate-spin text-brand-500" />
                      <span className="text-sm text-brand-500">AI is thinking...</span>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            {/* Chat Input */}
            <form onSubmit={handleSend} className="p-4 bg-white border-t border-brand-100 shrink-0">
              <div className="flex items-center gap-2 relative">
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  placeholder="Ask about this incident..."
                  className="flex-1 bg-brand-50 border border-brand-100 rounded-full px-4 py-2.5 text-sm focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 transition-all"
                />
                <button 
                  type="submit"
                  disabled={!input.trim() || isTyping}
                  className="w-10 h-10 bg-brand-900 text-white rounded-full flex items-center justify-center hover:bg-brand-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors shrink-0"
                >
                  <Send size={16} />
                </button>
              </div>
            </form>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}
