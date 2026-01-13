import { useState, useEffect } from "react";

interface TenantConfig {
    name: string;
    allowed_domains: string[];
    api_key?: string; // Added
    ui_config: {
        title?: string;
        primary_color?: string;
        logo_url?: string;
    };
}

export function BotSettings() {
    const [config, setConfig] = useState<TenantConfig | null>(null);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState("");
    const [success, setSuccess] = useState("");

    const token = localStorage.getItem("auth_token");

    useEffect(() => {
        fetchTenant();
    }, []);

    const fetchTenant = async () => {
        try {
            const res = await fetch("http://127.0.0.1:8000/tenants/me", {
                headers: { "Authorization": `Bearer ${token}` }
            });
            if (res.status === 404) {
                // No tenant yet, allow create
                setConfig({
                    name: "",
                    allowed_domains: ["*"],
                    ui_config: { title: "My Assistant", primary_color: "#2563eb" }
                });
            } else if (!res.ok) {
                throw new Error("Failed to fetch settings");
            } else {
                const data = await res.json();
                if (!data.ui_config) data.ui_config = {};
                setConfig(data);
            }
        } catch (err: any) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    const handleSave = async () => {
        setSaving(true);
        setError("");
        setSuccess("");
        try {
            const res = await fetch("http://127.0.0.1:8000/tenants/me", {
                method: "POST",
                headers: {
                    "Authorization": `Bearer ${token}`,
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(config)
            });

            if (!res.ok) throw new Error("Failed to save");

            const data = await res.json();
            setConfig(data);
            setSuccess("Settings saved successfully!");
        } catch (err: any) {
            setError(err.message);
        } finally {
            setSaving(false);
        }
    };

    if (loading) return <div>Loading...</div>;
    if (!config) return <div>Error loading config</div>;

    return (
        <div style={{ maxWidth: '600px' }}>
            <h1 style={{ fontSize: '24px', fontWeight: 700, marginBottom: '24px', color: '#0f172a' }}>Bot Settings</h1>

            {error && <div style={{ background: '#fee2e2', color: '#b91c1c', padding: '12px', borderRadius: '8px', marginBottom: '16px' }}>{error}</div>}
            {success && <div style={{ background: '#dcfce7', color: '#15803d', padding: '12px', borderRadius: '8px', marginBottom: '16px' }}>{success}</div>}

            <div style={{ backgroundColor: 'white', padding: '24px', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>

                {/* Basic Info */}
                <div style={{ marginBottom: '20px' }}>
                    <label style={{ display: 'block', marginBottom: '8px', fontWeight: 500, color: '#334155' }}>Bot Name</label>
                    <input
                        value={config.name}
                        onChange={(e) => setConfig({ ...config, name: e.target.value })}
                        style={{ width: '100%', padding: '10px', borderRadius: '6px', border: '1px solid #cbd5e1' }}
                        placeholder="e.g. Sales Assistant"
                    />
                </div>

                {/* Branding */}
                <div style={{ marginBottom: '20px' }}>
                    <label style={{ display: 'block', marginBottom: '8px', fontWeight: 500, color: '#334155' }}>Chat Title</label>
                    <input
                        value={config.ui_config?.title || ""}
                        onChange={(e) => setConfig({ ...config, ui_config: { ...config.ui_config, title: e.target.value } })}
                        style={{ width: '100%', padding: '10px', borderRadius: '6px', border: '1px solid #cbd5e1' }}
                        placeholder="Header title in the widget"
                    />
                </div>

                <div style={{ marginBottom: '20px' }}>
                    <label style={{ display: 'block', marginBottom: '8px', fontWeight: 500, color: '#334155' }}>Primary Color</label>
                    <div style={{ display: 'flex', gap: '12px' }}>
                        <input
                            type="color"
                            value={config.ui_config?.primary_color || "#2563eb"}
                            onChange={(e) => setConfig({ ...config, ui_config: { ...config.ui_config, primary_color: e.target.value } })}
                            style={{ height: '40px', width: '60px', padding: 0, border: 'none', cursor: 'pointer' }}
                        />
                        <input
                            value={config.ui_config?.primary_color || ""}
                            onChange={(e) => setConfig({ ...config, ui_config: { ...config.ui_config, primary_color: e.target.value } })}
                            style={{ flex: 1, padding: '10px', borderRadius: '6px', border: '1px solid #cbd5e1' }}
                            placeholder="#2563eb"
                        />
                    </div>
                </div>

                {/* API Key Display (Read Only) */}
                {config.api_key && (
                    <div style={{ marginBottom: '20px' }}>
                        <label style={{ display: 'block', marginBottom: '8px', fontWeight: 500, color: '#334155' }}>
                            API Key <span style={{ fontSize: '12px', color: '#ef4444', fontWeight: 400 }}>(Keep this private)</span>
                        </label>
                        <div style={{ display: 'flex', gap: '8px' }}>
                            <input
                                readOnly
                                value={config.api_key}
                                type="password"
                                style={{ flex: 1, padding: '10px', borderRadius: '6px', border: '1px solid #cbd5e1', backgroundColor: '#f1f5f9', color: '#64748b', fontFamily: 'monospace' }}
                            />
                            <button
                                onClick={() => {
                                    navigator.clipboard.writeText(config.api_key);
                                    setSuccess("API Key copied to clipboard!");
                                    setTimeout(() => setSuccess(""), 3000);
                                }}
                                style={{
                                    padding: '10px 16px',
                                    borderRadius: '6px',
                                    border: '1px solid #cbd5e1',
                                    backgroundColor: 'white',
                                    cursor: 'pointer',
                                    fontWeight: 500
                                }}
                            >
                                Copy
                            </button>
                        </div>
                    </div>
                )}

                {/* Domains */}
                <div style={{ marginBottom: '32px' }}>
                    <label style={{ display: 'block', marginBottom: '8px', fontWeight: 500, color: '#334155' }}>Allowed Domains</label>
                    <input
                        value={config.allowed_domains.join(", ")}
                        onChange={(e) => setConfig({ ...config, allowed_domains: e.target.value.split(",").map(d => d.trim()) })}
                        style={{ width: '100%', padding: '10px', borderRadius: '6px', border: '1px solid #cbd5e1' }}
                        placeholder="example.com, *"
                    />
                    <div style={{ fontSize: '12px', color: '#64748b', marginTop: '4px' }}>Comma separated. Use * for all.</div>
                </div>

                <button
                    onClick={handleSave}
                    disabled={saving}
                    style={{
                        backgroundColor: '#2563eb',
                        color: 'white',
                        padding: '12px 24px',
                        borderRadius: '8px',
                        border: 'none',
                        fontWeight: 600,
                        cursor: saving ? 'not-allowed' : 'pointer',
                        opacity: saving ? 0.7 : 1
                    }}
                >
                    {saving ? "Saving..." : "Save Changes"}
                </button>

            </div>
        </div>
    );
}
