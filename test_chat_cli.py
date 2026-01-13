import requests
import sys
import time

BASE_URL = "http://127.0.0.1:8000"

def get_or_create_tenant():
    print("--- 1. Tenant Setup ---")
    # Quick creation for testing
    try:
        r = requests.post(f"{BASE_URL}/tenants/", json={"name": "CLI Tester", "allowed_domains": ["*"]})
        r.raise_for_status()
        tenant = r.json()
        print(f"Created Tenant: {tenant['name']}")
        print(f"API Key: {tenant['api_key']}")
        return tenant['api_key']
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to backend. Is it running on port 8000?")
        sys.exit(1)
    except Exception as e:
        print(f"Error creating tenant: {e}")
        sys.exit(1)

def start_chat_session(api_key):
    print("\n--- 2. Starting Chat ---")
    headers = {"X-API-Key": api_key}
    try:
        r = requests.post(f"{BASE_URL}/chat/init", json={"app_type": "cli_test"}, headers=headers)
        r.raise_for_status()
        data = r.json()
        print(f"Session Started! Conversation ID: {data['conversation_id']}")
        return data['conversation_id']
    except Exception as e:
        print(f"Error starting chat: {e}")
        sys.exit(1)

def chat_loop(conversation_id):
    print("\n--- 3. Chat Room (Type 'quit' to exit) ---")
    print("Bot: Hello! I am your CLI Agent. How can I help?")
    
    while True:
        try:
            user_input = input("\nYou: ")
            if user_input.lower() in ['quit', 'exit']:
                print("Goodbye!")
                break
            
            # Send to Backend
            payload = {
                "conversation_id": conversation_id,
                "content": user_input,
                "role": "user"
            }
            r = requests.post(f"{BASE_URL}/chat/message", json=payload)
            r.raise_for_status()
            response = r.json()
            
            print(f"Bot: {response['content']}")
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    print("Initializing CLI Client...")
    
    # 1. Setup
    api_key = get_or_create_tenant()
    
    # 2. Connect
    conv_id = start_chat_session(api_key)
    
    # 3. Chat
    chat_loop(conv_id)

