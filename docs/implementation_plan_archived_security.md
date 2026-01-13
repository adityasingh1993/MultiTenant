
# Security Hardening Plan (Archived)

## Goal
Secure the WebSocket chat endpoint and reinforce MCP isolation to prevent unauthorized access and potential tenant leakage.

## User Review Required
> [!IMPORTANT]
> This change will require updating the frontend `loader.js` (or React app) to pass the `api_key` in the WebSocket URL query parameters.

## Proposed Changes

### WebSocket Security
#### [MODIFY] [chat.py](file:///e:/AntiGravityProj/MultiTenantAgent/backend/app/routers/chat.py)
- Update `websocket_endpoint` to accept `api_key` as a Query Parameter.
- Use `deps.get_current_tenant` logic (adapted for params) to validate the key *before* accepting the connection.
- Ensure the `conversation_id` belongs to the validated `tenant_id`.

### MCP Safety
#### [MODIFY] [agent_service.py](file:///e:/AntiGravityProj/MultiTenantAgent/backend/app/services/agent_service.py)
- explicit validation of `app_type` against the whitelist.
- (Future) Sandbox checking.

## Verification Plan
### Automated Tests
- Create `verify_security.py`:
    1. Try connecting to WS *without* key -> Expect Fail.
    2. Try connecting to WS with *wrong* key -> Expect Fail.
    3. Try connecting to WS with correct key but wrong conversation tenant -> Expect Fail.
