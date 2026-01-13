import { useState, useEffect } from "react";
import { Outlet, Navigate, Link, useLocation } from "react-router-dom";
import {
    LayoutDashboard,
    Settings,
    MessageSquare,
    LogOut,
    Menu,
    X,
    Users
} from "lucide-react";

export function DashboardLayout() {
    const [sidebarOpen, setSidebarOpen] = useState(true);
    const [user, setUser] = useState<any>(null);
    const [loading, setLoading] = useState(true);
    const location = useLocation();

    useEffect(() => {
        // 1. Check URL for token (from Dev Login or OAuth callback)
        const params = new URLSearchParams(location.search);
        const urlToken = params.get("token");

        if (urlToken) {
            localStorage.setItem("auth_token", urlToken);
            // Clean URL
            window.history.replaceState({}, document.title, "/dashboard");
        }

        // 2. Check LocalStorage
        const token = localStorage.getItem("auth_token");
        if (!token) {
            setLoading(false);
            return;
        }

        // Fetch User
        fetch("http://localhost:8000/auth/me", {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        })
            .then(res => {
                if (res.ok) return res.json();
                throw new Error("Unauthorized");
            })
            .then(userData => {
                setUser(userData);
                setLoading(false);
            })
            .catch(() => {
                localStorage.removeItem("auth_token");
                setLoading(false);
            });
    }, []);

    if (loading) return <div style={{ display: 'flex', height: '100vh', alignItems: 'center', justifyContent: 'center' }}>Loading...</div>;

    // Auth Guard
    if (!user) {
        return <Navigate to="/login" replace />;
    }

    const navItems = [
        { icon: LayoutDashboard, label: "Overview", path: "/dashboard" },
        { icon: MessageSquare, label: "Chat History", path: "/dashboard/chats" },
        { icon: Settings, label: "Bot Settings", path: "/dashboard/settings" },
    ];

    // Admin Only Items
    if (user.role === 'admin') {
        navItems.push({ icon: Users, label: "Manage Tenants", path: "/dashboard/tenants" });
    }

    return (
        <div style={{ display: 'flex', minHeight: '100vh', backgroundColor: '#f8fafc' }}>
            {/* Sidebar */}
            <aside style={{
                width: sidebarOpen ? '250px' : '0px',
                backgroundColor: '#1e293b',
                color: 'white',
                transition: 'width 0.3s',
                overflow: 'hidden',
                display: 'flex',
                flexDirection: 'column'
            }}>
                <div style={{ padding: '20px', fontSize: '20px', fontWeight: 'bold', display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <div style={{ width: '32px', height: '32px', backgroundColor: '#3b82f6', borderRadius: '8px' }}></div>
                    {sidebarOpen && "ChatAdmin"}
                </div>

                <nav style={{ flex: 1, padding: '20px 10px' }}>
                    {navItems.map((item) => {
                        const Icon = item.icon;
                        const isActive = location.pathname === item.path;
                        return (
                            <Link
                                key={item.path}
                                to={item.path}
                                style={{
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: '12px',
                                    padding: '12px 16px',
                                    borderRadius: '8px',
                                    marginBottom: '4px',
                                    color: isActive ? 'white' : '#94a3b8',
                                    backgroundColor: isActive ? '#334155' : 'transparent',
                                    textDecoration: 'none',
                                    transition: 'all 0.2s'
                                }}
                            >
                                <Icon size={20} />
                                <span style={{ fontWeight: 500 }}>{item.label}</span>
                            </Link>
                        )
                    })}
                </nav>

                <div style={{ padding: '20px', borderTop: '1px solid #334155' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '16px' }}>
                        {user.picture ? (
                            <img src={user.picture} style={{ width: '32px', height: '32px', borderRadius: '50%' }} />
                        ) : (
                            <div style={{ width: '32px', height: '32px', backgroundColor: '#475569', borderRadius: '50%' }}></div>
                        )}
                        <div style={{ overflow: 'hidden' }}>
                            <div style={{ fontSize: '14px', fontWeight: 600 }}>{user.email.split('@')[0]}</div>
                            <div style={{ fontSize: '11px', color: '#94a3b8' }}>{user.role}</div>
                        </div>
                    </div>
                    <button
                        onClick={() => {
                            localStorage.removeItem("auth_token");
                            window.location.href = "/login";
                        }}
                        style={{
                            display: 'flex',
                            alignItems: 'center',
                            gap: '8px',
                            color: '#ef4444',
                            background: 'none',
                            border: 'none',
                            cursor: 'pointer',
                            fontSize: '14px',
                            padding: '0'
                        }}
                    >
                        <LogOut size={16} /> Sign Out
                    </button>
                </div>
            </aside>

            {/* Main Content */}
            <main style={{ flex: 1, display: 'flex', flexDirection: 'column', height: '100vh', overflow: 'hidden' }}>
                <header style={{
                    height: '64px', backgroundColor: 'white', borderBottom: '1px solid #e2e8f0',
                    display: 'flex', alignItems: 'center', padding: '0 24px',
                    justifyContent: 'space-between'
                }}>
                    <button onClick={() => setSidebarOpen(!sidebarOpen)} style={{ background: 'none', border: 'none', cursor: 'pointer' }}>
                        {sidebarOpen ? <X size={24} color="#64748b" /> : <Menu size={24} color="#64748b" />}
                    </button>
                    {/* Breadcrumbs or Title could go here */}
                </header>

                <div style={{ flex: 1, padding: '32px', overflowY: 'auto' }}>
                    <Outlet />
                </div>
            </main>
        </div>
    );
}
