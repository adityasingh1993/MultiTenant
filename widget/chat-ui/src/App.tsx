import { useState, useEffect, useRef } from 'react';
import { Launcher } from './components/Launcher';
import { ChatWindow } from './components/ChatWindow';
import { MessageInput } from './components/MessageInput';
import { MessageCircle, Loader2 } from 'lucide-react';

const API_BASE = "http://127.0.0.1:8000";

interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: Date;
}

function App() {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [isConnected, setIsConnected] = useState(false);
  const [isTyping, setIsTyping] = useState(false);
  const [uiConfig, setUiConfig] = useState<{
    title?: string;
    primary_color?: string;
    logo_url?: string;
  }>({});

  // Refs for state accessed in event listeners/callbacks
  const wsRef = useRef<WebSocket | null>(null);
  const apiKeyRef = useRef<string | null>(null);
  const conversationIdRef = useRef<string | null>(null);

  // 1. Initial Handshake
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const apiKey = params.get("api_key");
    const appType = params.get("app_type") || "default";

    if (apiKey) {
      apiKeyRef.current = apiKey;
      initChat(apiKey, appType);
    }

    // Listen for Screenshots from Parent
    const handleMessage = (event: MessageEvent) => {
      if (event.data?.type === "SCREENSHOT_CAPTURED") {
        // Now using ref, so we get the current value
        if (conversationIdRef.current) {
          handleScreenshotUpload(event.data.image);
        } else {
          console.warn("Got screenshot but no conversation ID");
        }
      }
    };
    window.addEventListener("message", handleMessage);
    return () => window.removeEventListener("message", handleMessage);
  }, []);

  const initChat = async (apiKey: string, appType: string) => {
    try {
      const res = await fetch(`${API_BASE}/chat/init`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-API-Key": apiKey
        },
        body: JSON.stringify({ app_type: appType })
      });

      if (!res.ok) throw new Error("Init failed");

      const data = await res.json();
      conversationIdRef.current = data.conversation_id; // Set Ref

      if (data.ui_config) {
        setUiConfig(data.ui_config);
      }

      connectWebSocket(data.conversation_id);

      // Add initial greeting
      setMessages([{
        id: "welcome",
        role: "assistant",
        content: `Hello! I'm your ${data.app_type} agent. How can I help you today?`,
        timestamp: new Date()
      }]);

    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, {
        id: "error",
        role: "system",
        content: "Could not connect to the server. Please try again later.",
        timestamp: new Date()
      }]);
    }
  };

  const connectWebSocket = (cid: string) => {
    const ws = new WebSocket(`ws://127.0.0.1:8000/chat/ws/${cid}`);

    ws.onopen = () => setIsConnected(true);
    ws.onclose = () => setIsConnected(false);
    ws.onmessage = (event) => {
      setIsTyping(false);
      try {
        const text = event.data;
        setMessages(prev => [...prev, {
          id: Date.now().toString(),
          role: "assistant",
          content: text,
          timestamp: new Date()
        }]);
      } catch (e) { console.error(e) }
    };

    wsRef.current = ws;
  };

  const toggleWindow = () => {
    const newState = !isOpen;
    setIsOpen(newState);
    window.parent.postMessage({ type: "TOGGLE_WINDOW", isOpen: newState }, "*");
  };

  const sendMessage = async (text: string) => {
    if (!wsRef.current || !isConnected) return;

    setMessages(prev => [...prev, {
      id: Date.now().toString(),
      role: "user",
      content: text,
      timestamp: new Date()
    }]);

    setIsTyping(true); // Simulate waiting for bot
    wsRef.current.send(text);
  };

  const requestScreenCapture = () => {
    if (!conversationIdRef.current) return;
    window.parent.postMessage({ type: "CAPTURE_SCREEN", conversationId: conversationIdRef.current }, "*");
  };

  const handleScreenshotUpload = async (base64Image: string) => {
    const res = await fetch(base64Image);
    const blob = await res.blob();
    const file = new File([blob], "screenshot.png", { type: "image/png" });
    uploadFile(file);
  };

  const uploadFile = async (file: File) => {
    if (!conversationIdRef.current) return;

    const formData = new FormData();
    formData.append("file", file);
    formData.append("conversation_id", conversationIdRef.current);

    setMessages(prev => [...prev, {
      id: Date.now().toString(),
      role: "user",
      content: `[Uploading ${file.name}...]`,
      timestamp: new Date()
    }]);

    try {
      const res = await fetch(`${API_BASE}/chat/upload`, {
        method: "POST",
        body: formData,
        headers: {
          "X-API-Key": apiKeyRef.current || ""
        },
      });
      const data = await res.json();

      setMessages(prev => prev.map(m =>
        m.content.includes(`[Uploading ${file.name}`)
          ? { ...m, content: `Uploaded ${data.filename}` }
          : m
      ));

    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, {
        id: Date.now().toString(),
        role: "system",
        content: `Upload failed.`,
        timestamp: new Date()
      }]);
    }
  };

  if (!isOpen) {
    return <Launcher isOpen={isOpen} toggle={toggleWindow} />;
  }

  if (!apiKeyRef.current) {
    return (
      <div style={{
        display: 'flex',
        flexDirection: 'column',
        height: '100%',
        backgroundColor: '#ffffff',
        borderRadius: '16px',
        overflow: 'hidden',
        boxShadow: '0 12px 28px rgba(0,0,0,0.15)',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '20px',
        textAlign: 'center',
        fontFamily: "'Inter', sans-serif"
      }}>
        <div style={{ color: '#ef4444', marginBottom: '10px' }}>⚠️ Configuration Missing</div>
        <div style={{ fontSize: '13px', color: '#64748b' }}>
          API Key not found.<br />
          Please use the embed script with <code>data-api-key</code>.
        </div>
        <button
          onClick={toggleWindow}
          style={{
            marginTop: '20px',
            background: '#f1f5f9',
            border: 'none',
            padding: '8px 16px',
            borderRadius: '6px',
            cursor: 'pointer'
          }}
        >Close</button>
      </div>
    );
  }

  return (
    <div style={{
      display: 'flex',
      flexDirection: 'column',
      height: '100%',
      backgroundColor: '#ffffff',
      borderRadius: '16px',
      overflow: 'hidden',
      boxShadow: '0 12px 28px rgba(0,0,0,0.15)',
      fontFamily: "'Inter', sans-serif"
    }}>
      {/* Premium Header */}
      <div style={{
        padding: '20px',
        background: uiConfig.primary_color
          ? `linear-gradient(135deg, ${uiConfig.primary_color} 0%, ${uiConfig.primary_color}ee 100%)`
          : 'linear-gradient(135deg, #4f46e5 0%, #2563eb 100%)',
        color: 'white',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <div style={{
            background: 'rgba(255,255,255,0.2)',
            padding: '8px',
            borderRadius: '10px'
          }}>
            <MessageCircle size={20} />
          </div>
          <div>
            <div style={{ fontWeight: 600, fontSize: '16px' }}>{uiConfig.title || 'Assistant'}</div>
            <div style={{ fontSize: '12px', opacity: 0.9, display: 'flex', alignItems: 'center', gap: '4px' }}>
              <span style={{
                width: '6px',
                height: '6px',
                borderRadius: '50%',
                backgroundColor: isConnected ? '#4ade80' : '#f87171'
              }} />
              {isConnected ? 'Online' : 'Reconnecting...'}
            </div>
          </div>
        </div>
        <button
          onClick={toggleWindow}
          style={{
            background: 'rgba(255,255,255,0.15)',
            border: 'none',
            color: 'white',
            cursor: 'pointer',
            borderRadius: '50%',
            width: '32px',
            height: '32px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            transition: 'background 0.2s'
          }}
          onMouseOver={e => e.currentTarget.style.background = 'rgba(255,255,255,0.25)'}
          onMouseOut={e => e.currentTarget.style.background = 'rgba(255,255,255,0.15)'}
        >
          ✕
        </button>
      </div>

      {/* Messages */}
      <ChatWindow messages={messages} />

      {/* Typing Indicator if needed */}
      {isTyping && (
        <div style={{ padding: '0 20px 10px', fontSize: '12px', color: '#94a3b8', display: 'flex', alignItems: 'center', gap: '6px' }}>
          <Loader2 size={12} className="animate-spin" /> Agent is typing...
        </div>
      )}

      {/* Input */}
      <MessageInput
        onSendMessage={sendMessage}
        onUploadFile={uploadFile}
        onScreenCapture={requestScreenCapture}
        disabled={!isConnected}
      />
    </div>
  );
}

export default App;
