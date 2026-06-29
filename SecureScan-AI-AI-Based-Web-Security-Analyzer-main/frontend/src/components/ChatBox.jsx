import React, { useState, useRef, useEffect } from 'react';
import { sendChat } from '../services/api';
import { Send, Loader2, Bot, User } from 'lucide-react';

const ChatBox = ({ scanId }) => {
    const [messages, setMessages] = useState([
        { role: 'ai', content: 'Hello! I am SecureScan AI. Do you have any questions about this report?' }
    ]);
    const [input, setInput] = useState('');
    const [loading, setLoading] = useState(false);
    const messagesEndRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const handleSend = async (e) => {
        e.preventDefault();
        if (!input.trim() || loading) return;

        const userMsg = { role: 'user', content: input.trim() };
        setMessages(prev => [...prev, userMsg]);
        setInput('');
        setLoading(true);

        try {
            const data = await sendChat(scanId, userMsg.content);
            setMessages(prev => [...prev, { role: 'ai', content: data.answer }]);
        } catch (err) {
            console.error(err);
            setMessages(prev => [...prev, { role: 'ai', content: 'Sorry, I encountered an error communicating with the server.' }]);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="flex flex-col h-[500px] bg-gray-900 border border-gray-800 rounded-xl overflow-hidden shadow-lg">
            <div className="bg-gray-800 px-4 py-3 border-b border-gray-700 font-bold text-gray-200 flex items-center gap-2">
                <Bot className="w-5 h-5 text-blue-400" /> AI Assistant
            </div>
            
            <div className="flex-1 overflow-y-auto p-4 flex flex-col gap-4 bg-gray-950/50">
                {messages.map((msg, idx) => (
                    <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                        {msg.role === 'ai' && <Bot className="w-6 h-6 text-gray-500 mr-2 mt-1 flex-shrink-0" />}
                        <div 
                            className={`max-w-[80%] px-4 py-2.5 text-sm leading-relaxed ${
                                msg.role === 'user' 
                                ? 'bg-blue-600 text-white rounded-2xl rounded-tr-sm shadow-md' 
                                : 'bg-gray-800 text-gray-100 rounded-2xl rounded-tl-sm shadow-md border border-gray-700'
                            }`}
                        >
                            {msg.content}
                        </div>
                        {msg.role === 'user' && <User className="w-6 h-6 text-blue-500 ml-2 mt-1 flex-shrink-0" />}
                    </div>
                ))}
                {loading && (
                    <div className="flex justify-start">
                        <Bot className="w-6 h-6 text-gray-500 mr-2 mt-1 flex-shrink-0" />
                        <div className="bg-gray-800 text-gray-100 rounded-2xl rounded-tl-sm px-4 py-3 flex items-center shadow-md border border-gray-700">
                            <Loader2 className="w-4 h-4 animate-spin text-blue-400" />
                        </div>
                    </div>
                )}
                <div ref={messagesEndRef} />
            </div>

            <form onSubmit={handleSend} className="p-3 bg-gray-900 border-t border-gray-800 flex gap-2">
                <input
                    type="text"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    placeholder="Ask about fixing vulnerabilities..."
                    className="flex-1 bg-gray-950 border border-gray-700 text-white rounded-lg px-4 py-2 text-sm focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition-colors"
                    disabled={loading}
                />
                <button 
                    type="submit" 
                    disabled={loading}
                    className="bg-blue-600 hover:bg-blue-500 disabled:bg-gray-700 text-white p-2 rounded-lg transition-colors flex items-center justify-center shadow-lg"
                >
                    <Send className="w-5 h-5" />
                </button>
            </form>
        </div>
    );
};

export default ChatBox;
