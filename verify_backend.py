import requests
import sys

BASE_URL = "http://127.0.0.1:8000"

def test_backend():
    print("Testing Backend...")
    
    # 1. Create Tenant
    try:
        r = requests.post(f"{BASE_URL}/tenants/", json={"name": "Test Client", "allowed_domains": ["*"]})
        r.raise_for_status()
        tenant = r.json()
        print(f"[OK] Created Tenant: {tenant['name']} (Key: {tenant['api_key']})")
        api_key = tenant['api_key']
        tenant_id = tenant['id']
    except Exception as e:
        print(f"[FAIL] Create Tenant: {e}")
        return

    # 2. Config App
    try:
        r = requests.post(f"{BASE_URL}/tenants/{tenant_id}/apps", json={
            "app_type": "sales",
            "system_prompt": "You are a sales bot.",
            "llm_config": {"model": "gpt-3.5-turbo"}
        })
        r.raise_for_status()
        print(f"[OK] Configured App 'sales'")
    except Exception as e:
        print(f"[FAIL] Config App: {e}")
        return

    # 3. Init Chat
    try:
        headers = {"X-API-Key": api_key}
        r = requests.post(f"{BASE_URL}/chat/init", json={"app_type": "sales"}, headers=headers)
        r.raise_for_status()
        chat_data = r.json()
        conversation_id = chat_data['conversation_id']
        print(f"[OK] Init Chat: {conversation_id}")
    except Exception as e:
        print(f"[FAIL] Init Chat: {e}")
        return

    # 4. Upload File (Simulation)
    try:
        files = {'file': ('test.txt', b'Hello world content for context', 'text/plain')}
        data = {'conversation_id': conversation_id}
        # Note: Upload might need API Key depending on implementation
        r = requests.post(f"{BASE_URL}/chat/upload", files=files, data=data, headers=headers)
        r.raise_for_status()
        upload_res = r.json()
        print(f"[OK] Upload File: {upload_res['filename']}")
    except Exception as e:
        print(f"[FAIL] Upload File: {e}")
        return

    print("\nALL TESTS PASSED")

if __name__ == "__main__":
    test_backend()
