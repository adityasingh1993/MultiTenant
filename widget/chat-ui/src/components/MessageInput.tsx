import { useState, useRef, type KeyboardEvent } from 'react';
import { Send, Paperclip, Camera } from 'lucide-react';

interface MessageInputProps {
    onSendMessage: (text: string) => void;
    onUploadFile: (file: File) => void;
    onScreenCapture: () => void;
    disabled?: boolean;
}

export function MessageInput({ onSendMessage, onUploadFile, onScreenCapture, disabled }: MessageInputProps) {
    const [text, setText] = useState("");
    const fileInputRef = useRef<HTMLInputElement>(null);

    const handleSend = () => {
        if (!text.trim()) return;

        // Check for @screen trigger (case-insensitive)
        if (text.toLowerCase().includes("@screen")) {
            onScreenCapture();

            // Remove the trigger word from the message
            const remainingText = text.replace(/@screen/i, "").trim();

            if (!remainingText) {
                setText("");
                return;
            }

            // If there is other text, send it as a message
            onSendMessage(remainingText);
            setText("");
            return;
        }

        onSendMessage(text);
        setText("");
    };

    const handleKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSend();
        }
    };

    return (
        <div style={{
            padding: '16px',
            borderTop: '1px solid #f0f0f0',
            backgroundColor: 'white',
            display: 'flex',
            alignItems: 'center',
            gap: '8px'
        }}>
            <button
                onClick={() => fileInputRef.current?.click()}
                title="Upload File"
                style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#64748b' }}
            >
                <Paperclip size={20} />
            </button>
            <input
                type="file"
                ref={fileInputRef}
                style={{ display: 'none' }}
                onChange={(e) => {
                    if (e.target.files && e.target.files[0]) {
                        onUploadFile(e.target.files[0]);
                    }
                }}
            />

            <button
                onClick={onScreenCapture}
                title="Capture Screen"
                style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#64748b' }}
            >
                <Camera size={20} />
            </button>

            <input
                type="text"
                placeholder="Type a message..."
                value={text}
                onChange={(e) => setText(e.target.value)}
                onKeyDown={handleKeyDown}
                disabled={disabled}
                style={{
                    flex: 1,
                    padding: '10px 14px',
                    borderRadius: '20px',
                    border: '1px solid #e2e8f0',
                    outline: 'none',
                    fontSize: '14px',
                }}
            />

            <button
                onClick={handleSend}
                disabled={disabled || !text.trim()}
                style={{
                    background: '#2563eb',
                    color: 'white',
                    border: 'none',
                    borderRadius: '50%',
                    width: '36px',
                    height: '36px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    cursor: 'pointer',
                    opacity: disabled || !text.trim() ? 0.5 : 1
                }}
            >
                <Send size={18} />
            </button>
        </div>
    );
}
