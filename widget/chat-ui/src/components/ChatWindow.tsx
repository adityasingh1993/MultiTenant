import { useEffect, useRef } from 'react';

interface Message {
    id: string;
    role: 'user' | 'assistant' | 'system';
    content: string;
    timestamp: Date;
}

interface ChatWindowProps {
    messages: Message[];
}

export function ChatWindow({ messages }: ChatWindowProps) {
    const bottomRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages]);

    return (
        <div style={{
            flex: 1,
            overflowY: 'auto',
            padding: '16px',
            display: 'flex',
            flexDirection: 'column',
            gap: '12px',
            backgroundColor: '#f8fafc'
        }}>
            {messages.map((msg, idx) => {
                const isUser = msg.role === 'user';
                const isSystem = msg.role === 'system';

                if (isSystem) {
                    return (
                        <div key={idx} style={{ textAlign: 'center', fontSize: '11px', color: '#94a3b8', margin: '8px 0' }}>
                            {msg.content}
                        </div>
                    );
                }

                return (
                    <div
                        key={idx}
                        style={{
                            alignSelf: isUser ? 'flex-end' : 'flex-start',
                            maxWidth: '80%',
                            backgroundColor: isUser ? '#2563eb' : 'white',
                            color: isUser ? 'white' : '#1e293b',
                            padding: '10px 14px',
                            borderRadius: '12px',
                            borderBottomRightRadius: isUser ? '2px' : '12px',
                            borderBottomLeftRadius: isUser ? '12px' : '2px',
                            boxShadow: '0 1px 2px rgba(0,0,0,0.05)',
                            fontSize: '14px',
                            lineHeight: '1.5',
                            whiteSpace: 'pre-wrap'
                        }}
                    >
                        {msg.content}
                    </div>
                );
            })}
            <div ref={bottomRef} />
        </div>
    );
}
