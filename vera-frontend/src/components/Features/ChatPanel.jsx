import React, { useState, useEffect, useRef } from 'react';
import { api } from '../../api/client';
import { useAssets } from '../../context/AssetsContext';

const ChatPanel = () => {
    const [messages, setMessages] = useState([]);
    const [inputValue, setInputValue] = useState('');
    const [isTyping, setIsTyping] = useState(false);
    const messagesEndRef = useRef(null);

    // Hardcoded project ID for MVP
    const PROJECT_ID = 1;

    useEffect(() => {
        loadHistory();
    }, []);

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const loadHistory = async () => {
        try {
            const history = await api.getHistory(PROJECT_ID);
            // Map DB history to UI format if needed
            // Assuming DB returns { role, content } which matches our UI
            setMessages(history);
        } catch (error) {
            console.error("Failed to load chat history:", error);
            // Fallback welcome message
            setMessages([
                { role: 'assistant', content: 'Hello! I am V.E.R.A. How can I help you edit your video today?' }
            ]);
        }
    };

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    const { activeAsset } = useAssets();

    const handleSendMessage = async () => {
        if (!inputValue.trim()) return;

        const userMessage = { role: 'user', content: inputValue };
        setMessages(prev => [...prev, userMessage]);
        const currentInput = inputValue;
        setInputValue('');
        setIsTyping(true);

        try {
            // 1. Save User Message
            await api.sendMessage(PROJECT_ID, userMessage.content);

            // 2. Check for Command - Use Claude agent orchestrator
            if (activeAsset && activeAsset.type === 'video') {

                // Notify user that Claude agent is orchestrating
                const orchestrationMessage = "Understood. Orchestrating workflow with Claude agent...";
                setMessages(prev => [...prev, { role: 'assistant', content: orchestrationMessage }]);
                await api.sendMessage(PROJECT_ID, orchestrationMessage);

                // 3. Run Full Pipeline (ProPainter + FLUX)
                // Claude agent orchestrator will handle the workflow
                const result = await api.runPipeline(
                    activeAsset.url,
                    currentInput,
                    500,
                    500,
                    PROJECT_ID
                );

                if (result.status === 'success') {
                    const aiMessage = {
                        role: 'assistant',
                        content: `Workflow complete!\n\nStep 1: ProPainter removed objects from video\nStep 2: FLUX generated replacement: ${result.asset_url}\n\nFinal video: ${result.video_url}`
                    };
                    setMessages(prev => [...prev, aiMessage]);
                    await api.sendMessage(PROJECT_ID, aiMessage.content);
                } else {
                    throw new Error("Pipeline failed");
                }

            } else {
                // Standard Chat Response
                const responseContent = activeAsset
                    ? "I can help you edit this video. Just describe what you'd like to change!"
                    : "Please load a video from the sidebar first, then tell me what you'd like to edit.";
                const aiMessage = { role: 'assistant', content: responseContent };
                setMessages(prev => [...prev, aiMessage]);
                await api.sendMessage(PROJECT_ID, responseContent);
            }

        } catch (error) {
            console.error("Error processing message:", error);
            const errorMessage = "Sorry, I encountered an error. Make sure the backend is running and ProPainter API is accessible.";
            setMessages(prev => [...prev, { role: 'assistant', content: errorMessage }]);
            await api.sendMessage(PROJECT_ID, errorMessage);
        } finally {
            setIsTyping(false);
        }
    };

    const handleKeyPress = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSendMessage();
        }
    };

    return (
        <div className="glass-panel" style={{
            height: '100%',
            display: 'flex',
            flexDirection: 'column',
            borderLeft: '1px solid rgba(255, 255, 255, 0.1)'
        }}>
            <div style={{
                padding: '1rem',
                borderBottom: '1px solid rgba(255, 255, 255, 0.1)',
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem'
            }}>
                <div style={{
                    width: '8px',
                    height: '8px',
                    borderRadius: '50%',
                    backgroundColor: '#00ff88',
                    boxShadow: '0 0 10px #00ff88'
                }} />
                <span style={{ fontWeight: 600, fontSize: '0.9rem' }}>V.E.R.A Assistant</span>
            </div>

            <div style={{
                flex: 1,
                overflowY: 'auto',
                padding: '1rem',
                display: 'flex',
                flexDirection: 'column',
                gap: '1rem'
            }}>
                {messages.map((msg, index) => (
                    <div key={index} style={{
                        alignSelf: msg.role === 'user' ? 'flex-end' : 'flex-start',
                        maxWidth: '85%',
                        padding: '0.8rem 1rem',
                        borderRadius: '12px',
                        backgroundColor: msg.role === 'user' ? 'rgba(124, 58, 237, 0.5)' : 'rgba(255, 255, 255, 0.05)',
                        border: '1px solid rgba(255, 255, 255, 0.1)',
                        fontSize: '0.9rem',
                        lineHeight: '1.4'
                    }}>
                        {msg.content}
                    </div>
                ))}
                {isTyping && (
                    <div style={{
                        alignSelf: 'flex-start',
                        padding: '0.5rem 1rem',
                        backgroundColor: 'rgba(255, 255, 255, 0.05)',
                        borderRadius: '12px',
                        fontSize: '0.8rem',
                        color: 'rgba(255, 255, 255, 0.5)'
                    }}>
                        V.E.R.A is thinking...
                    </div>
                )}
                <div ref={messagesEndRef} />
            </div>

            <div style={{
                padding: '1rem',
                borderTop: '1px solid rgba(255, 255, 255, 0.1)'
            }}>
                <div style={{
                    display: 'flex',
                    gap: '0.5rem',
                    backgroundColor: 'rgba(0, 0, 0, 0.3)',
                    padding: '0.5rem',
                    borderRadius: '8px',
                    border: '1px solid rgba(255, 255, 255, 0.1)'
                }}>
                    <input
                        type="text"
                        value={inputValue}
                        onChange={(e) => setInputValue(e.target.value)}
                        onKeyPress={handleKeyPress}
                        placeholder="Ask V.E.R.A to edit..."
                        style={{
                            flex: 1,
                            background: 'transparent',
                            border: 'none',
                            color: 'white',
                            outline: 'none',
                            fontSize: '0.9rem'
                        }}
                    />
                    <button
                        onClick={handleSendMessage}
                        style={{
                            background: 'var(--accent-primary)',
                            border: 'none',
                            borderRadius: '4px',
                            padding: '0.5rem',
                            cursor: 'pointer',
                            color: 'white',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center'
                        }}
                    >
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                            <line x1="22" y1="2" x2="11" y2="13"></line>
                            <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
                        </svg>
                    </button>
                </div>
            </div>
        </div>
    );
};

export default ChatPanel;
