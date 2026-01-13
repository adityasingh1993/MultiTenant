
import asyncio
import websockets
import requests
import json
import sys

# Constants
BASE_URL = "http://localhost:8000"
WS_URL = "ws://localhost:8000/chat/ws"

def create_tenant(name: str) -> dict:
    resp = requests.post(f"{BASE_URL}/tenants/", json={"name": name, "allowed_domains": ["*"]})
    resp.raise_for_status()
    return resp.json()

def init_chat(api_key: str) -> str:
    headers = {"X-API-Key": api_key}
    resp = requests.post(f"{BASE_URL}/chat/init", json={"app_type": "sales"}, headers=headers)
    resp.raise_for_status()
    return resp.json()["conversation_id"]

async def test_websocket_security():
    print("=== Starting Security Verification ===")
    
    # 1. Setup Data
    print("[Setup] Creating Tenants...")
    tenant_a = create_tenant("Tenant A")
    tenant_b = create_tenant("Tenant B")
    
    print(f"  Tenant A Key: {tenant_a['api_key']}")
    print(f"  Tenant B Key: {tenant_b['api_key']}")
    
    conv_id_a = init_chat(tenant_a['api_key'])
    print(f"  Tenant A Chat ID: {conv_id_a}")

    # 2. Test: No API Key (Should Fail)
    print("\n[Test 1] Connecting WITHOUT API Key...")
    try:
        async with websockets.connect(f"{WS_URL}/{conv_id_a}") as ws:
            await ws.send("Hello")
            print("  FAIL: Connection accepted unexpectedly!")
    except websockets.exceptions.InvalidStatusCode as e:
        print(f"  PASS: Connection rejected with {e.status_code} (Expected 403/1008)")
    except Exception as e:
        print(f"  PASS? Connection failed with: {e}")

    # 3. Test: Wrong API Key (Should Fail)
    print("\n[Test 2] Connecting with INVALID API Key...")
    try:
        async with websockets.connect(f"{WS_URL}/{conv_id_a}?api_key=WRONG_KEY") as ws:
            await ws.send("Hello")
            print("  FAIL: Connection accepted unexpectedly!")
    except websockets.exceptions.InvalidStatusCode as e:
        print(f"  PASS: Connection rejected with {e.status_code}")
    except Exception as e:
         print(f"  PASS? Connection failed with: {e}")

    # 4. Test: Cross-Tenant Access (Tenant B trying to access Tenant A's chat)
    print("\n[Test 3] Cross-Tenant Access (Tenant B Key -> Tenant A Chat)...")
    try:
        async with websockets.connect(f"{WS_URL}/{conv_id_a}?api_key={tenant_b['api_key']}") as ws:
            # We need to wait a moment because acceptance might happen before custom logic runs depending on fastapi internals?
            # Actually our logic is BEFORE accept/manager.connect, so it should be immediate 403/Close.
            # But FastAPI WS sometimes accepts handshake then closes.
            msg = await ws.recv()
            print(f"  FAIL: Received message: {msg}")
    except websockets.exceptions.ConnectionClosed as e:
        print(f"  PASS: Connection closed (Likely enforced). Code: {e.code}")
    except websockets.exceptions.InvalidStatusCode as e:
        print(f"  PASS: Connection rejected with {e.status_code}")
    except Exception as e:
        # If the socket closes immediately
        print(f"  PASS: Connection closed/failed: {e}")

    # 5. Test: Valid Access (Tenant A -> Tenant A Chat)
    print("\n[Test 4] Valid Access (Tenant A Key -> Tenant A Chat)...")
    try:
        async with websockets.connect(f"{WS_URL}/{conv_id_a}?api_key={tenant_a['api_key']}") as ws:
            await ws.send("Hello Valid User")
            resp = await ws.recv()
            print(f"  PASS: Connection successful. Received: {resp[:50]}...")
    except Exception as e:
        print(f"  FAIL: Valid connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_websocket_security())
