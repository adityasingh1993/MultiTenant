import { useEffect, useState } from "react";
import { Users, MessageSquare, Activity } from "lucide-react";

export function Overview() {
    const [stats, setStats] = useState({ active_chats: 0, total_messages: 0, total_tenants: 0 });
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const token = localStorage.getItem("auth_token");
        fetch("http://localhost:8000/tenants/stats", {
            headers: { "Authorization": `Bearer ${token}` }
        })
            .then(res => res.json())
            .then(data => setStats(data))
            .catch(err => console.error(err))
            .finally(() => setLoading(false));
    }, []);

    const StatCard = ({ title, value, icon: Icon, color }: any) => (
        <div style={{ backgroundColor: 'white', padding: '24px', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)', display: 'flex', alignItems: 'center', gap: '16px' }}>
            <div style={{ padding: '12px', borderRadius: '8px', backgroundColor: `${color}15`, color: color }}>
                <Icon size={24} />
            </div>
            <div>
                <div style={{ color: '#64748b', fontSize: '14px', fontWeight: 500 }}>{title}</div>
                <div style={{ fontSize: '28px', fontWeight: 700, marginTop: '4px', color: '#0f172a' }}>
                    {loading ? "..." : value}
                </div>
            </div>
        </div>
    );

    return (
        <div>
            <h1 style={{ fontSize: '24px', fontWeight: 700, marginBottom: '24px', color: '#0f172a' }}>Overview</h1>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '24px' }}>
                <StatCard title="Active Chats" value={stats.active_chats} icon={MessageSquare} color="#2563eb" />
                <StatCard title="Total Messages" value={stats.total_messages} icon={Activity} color="#10b981" />
                {stats.total_tenants > 1 && (
                    <StatCard title="Active Tenants" value={stats.total_tenants} icon={Users} color="#8b5cf6" />
                )}
            </div>
        </div>
    );
}
