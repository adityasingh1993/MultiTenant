import requests
import sys

BASE_URL = "http://127.0.0.1:8000"

def create_branded_tenant():
    print("--- Creating Branded Tenant ---")
    
    # Custom Branding Config
    ui_config = {
        "title": "Pizza Hut Support",
        "primary_color": "#e11d48", # Red color
        "logo_url": "https://example.com/logo.png"
    }

    payload = {
        "name": "Pizza Hut",
        "allowed_domains": ["*"],
        "ui_config": ui_config
    }
    
    try:
        r = requests.post(f"{BASE_URL}/tenants/", json=payload)
        r.raise_for_status()
        tenant = r.json()
        print(f"[SUCCESS] Created Tenant: {tenant['name']}")
        print(f"API Key: {tenant['api_key']}")
        print(f"Full Response: {tenant}") # Debug full response
        print(f"UI Config: {tenant.get('ui_config')}")
        return tenant['api_key']
    except Exception as e:
        print(f"[ERROR] Failed to create tenant: {e}")
        return None

if __name__ == "__main__":
    create_branded_tenant()
