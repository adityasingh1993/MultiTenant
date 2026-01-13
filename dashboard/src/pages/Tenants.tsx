import { useState, useEffect } from "react";
import { Plus, Search, MoreVertical, Loader2 } from "lucide-react";

interface Tenant {
    id: string;
    name: string;
    created_at: string;
    api_key: string;
}

export function Tenants() {
    const [tenants, setTenants] = useState<Tenant[]>([]);
    const [loading, setLoading] = useState(true);
    const [showModal, setShowModal] = useState(false);
    const [newTenantName, setNewTenantName] = useState("");
    const [creating, setCreating] = useState(false);

    useEffect(() => {
        fetchTenants();
    }, []);

    const fetchTenants = () => {
        const token = localStorage.getItem("auth_token");
        fetch("http://localhost:8000/tenants/all", {
            headers: { "Authorization": `Bearer ${token}` }
        })
            .then(res => {
                if (res.status === 403) throw new Error("Access Denied");
                return res.json();
            })
            .then(data => setTenants(data))
            .catch(err => console.error(err))
            .finally(() => setLoading(false));
    };

    const handleCreateTenant = async () => {
        if (!newTenantName) return;
        setCreating(true);
        const token = localStorage.getItem("auth_token");
        try {
            const res = await fetch("http://localhost:8000/tenants/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                },
                body: JSON.stringify({ name: newTenantName, allowed_domains: ["*"] })
            });
            if (res.ok) {
                setShowModal(false);
                setNewTenantName("");
                fetchTenants();
            }
        } catch (error) {
            console.error("Failed to create tenant", error);
        } finally {
            setCreating(false);
        }
    };

    return (
        <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
                <h1 style={{ fontSize: '24px', fontWeight: 700, color: '#0f172a' }}>Manage Tenants</h1>
                <button
                    onClick={() => setShowModal(true)}
                    style={{
                        backgroundColor: '#2563eb', color: 'white', padding: '10px 16px', borderRadius: '8px',
                        border: 'none', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer'
                    }}
                >
                    <Plus size={18} /> Onboard Tenant
                </button>
            </div>

            <div style={{ backgroundColor: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)', overflow: 'hidden' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
                    <thead style={{ backgroundColor: '#f8fafc', borderBottom: '1px solid #e2e8f0' }}>
                        <tr>
                            <th style={{ padding: '16px', fontSize: '12px', fontWeight: 600, color: '#64748b' }}>NAME</th>
                            <th style={{ padding: '16px', fontSize: '12px', fontWeight: 600, color: '#64748b' }}>ID</th>
                            <th style={{ padding: '16px', fontSize: '12px', fontWeight: 600, color: '#64748b' }}>API KEY</th>
                            <th style={{ padding: '16px', fontSize: '12px', fontWeight: 600, color: '#64748b' }}>CREATED AT</th>
                        </tr>
                    </thead>
                    <tbody>
                        {loading ? (
                            <tr><td colSpan={4} style={{ padding: '24px', textAlign: 'center', color: '#64748b' }}>Loading...</td></tr>
                        ) : tenants.map((tenant: any) => (
                            <tr key={tenant.id} style={{ borderBottom: '1px solid #f1f5f9' }}>
                                <td style={{ padding: '16px', fontWeight: 500, color: '#0f172a' }}>{tenant.name}</td>
                                <td style={{ padding: '16px', fontFamily: 'monospace', color: '#64748b', fontSize: '12px' }}>{tenant.id}</td>
                                <td style={{ padding: '16px', fontFamily: 'monospace', color: '#64748b', fontSize: '12px' }}>
                                    {tenant.api_key ? (
                                        <span
                                            style={{ cursor: 'pointer', textDecoration: 'underline' }}
                                            onClick={() => navigator.clipboard.writeText(tenant.api_key)}
                                            title="Click to Copy"
                                        >
                                            {tenant.api_key.substring(0, 8)}...
                                        </span>
                                    ) : '-'}
                                </td>
                                <td style={{ padding: '16px', color: '#64748b', fontSize: '14px' }}>
                                    {new Date(tenant.created_at || Date.now()).toLocaleDateString()}
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>

            {/* Modal */}
            {showModal && (
                <div style={{
                    position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
                    backgroundColor: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center'
                }}>
                    <div style={{ backgroundColor: 'white', padding: '24px', borderRadius: '12px', width: '400px' }}>
                        <h2 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '16px' }}>Onboard New Tenant</h2>
                        <input
                            value={newTenantName}
                            onChange={(e) => setNewTenantName(e.target.value)}
                            placeholder="Tenant Name (e.g. Acme Corp)"
                            style={{ width: '100%', padding: '10px', borderRadius: '6px', border: '1px solid #cbd5e1', marginBottom: '24px' }}
                        />
                        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '12px' }}>
                            <button
                                onClick={() => setShowModal(false)}
                                style={{ padding: '8px 16px', borderRadius: '6px', border: '1px solid #cbd5e1', backgroundColor: 'white', cursor: 'pointer' }}
                            >
                                Cancel
                            </button>
                            <button
                                onClick={handleCreateTenant}
                                disabled={creating}
                                style={{ padding: '8px 16px', borderRadius: '6px', border: 'none', backgroundColor: '#2563eb', color: 'white', cursor: 'pointer' }}
                            >
                                {creating ? "Creating..." : "Create Tenant"}
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
