import { useState, useEffect } from "react";
import { Loader2 } from "lucide-react";

export function Login() {
    const handleLogin = () => {
        // Redirect to backend auth - FORCE LOCALHOST
        window.location.href = "http://localhost:8000/auth/login";
    };

    return (
        <div style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            height: '100vh',
            backgroundColor: '#f8fafc',
            fontFamily: "'Inter', sans-serif"
        }}>
            <div style={{
                background: 'white',
                padding: '40px',
                borderRadius: '12px',
                boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
                textAlign: 'center',
                maxWidth: '400px',
                width: '100%'
            }}>
                <h1 style={{ fontSize: '24px', fontWeight: 'bold', marginBottom: '8px', color: '#0f172a' }}>
                    Welcome Back
                </h1>
                <p style={{ color: '#64748b', marginBottom: '32px' }}>
                    Sign in to manage your AI Agents
                </p>

                <button
                    onClick={handleLogin}
                    style={{
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        width: '100%',
                        padding: '12px',
                        backgroundColor: '#ffffff',
                        border: '1px solid #cbd5e1',
                        borderRadius: '8px',
                        fontSize: '16px',
                        fontWeight: 500,
                        color: '#1e293b',
                        cursor: 'pointer',
                        transition: 'all 0.2s',
                        gap: '12px'
                    }}
                    onMouseOver={(e) => e.currentTarget.style.backgroundColor = '#f1f5f9'}
                    onMouseOut={(e) => e.currentTarget.style.backgroundColor = 'white'}
                >
                    <img src="https://www.svgrepo.com/show/475656/google-color.svg" alt="Google" style={{ width: '20px', height: '20px' }} />
                    Sign in with Google
                </button>

                <div style={{ marginTop: '20px', borderTop: '1px solid #e2e8f0', paddingTop: '20px' }}>
                    <button
                        onClick={() => window.location.href = "http://localhost:8000/auth/dev-login"}
                        style={{
                            fontSize: '14px',
                            color: '#64748b',
                            background: 'none',
                            border: 'none',
                            textDecoration: 'underline',
                            cursor: 'pointer'
                        }}
                    >
                        Skip Login (Dev Mode)
                    </button>
                </div>
            </div>
        </div>
    );
}
