import { MessageCircle, X } from 'lucide-react';

interface LauncherProps {
    isOpen: boolean;
    toggle: () => void;
}

export function Launcher({ isOpen, toggle }: LauncherProps) {
    return (
        <button
            onClick={toggle}
            style={{
                position: 'fixed',
                bottom: '20px',
                right: '20px',
                width: '60px',
                height: '60px',
                borderRadius: '50%',
                backgroundColor: '#2563eb', // Nice blue
                color: 'white',
                border: 'none',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                boxShadow: '0 4px 12px rgba(37, 99, 235, 0.4)',
                transition: 'all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275)',
                transform: isOpen ? 'rotate(90deg)' : 'rotate(0deg)',
                zIndex: 1000
            }}
        >
            {isOpen ? <X size={28} /> : <MessageCircle size={28} />}
        </button>
    );
}
