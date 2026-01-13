# Implementation Plan - MCP Agent Integration

## Goal Description
Verify and finalize the integration of the Model Context Protocol (MCP) into the Multi-Tenant Agent backend. This includes ensuring the [AgentService](file:///e:/AntiGravityProj/MultiTenantAgent/backend/app/services/agent_service.py#11-148) correctly communicates with local MCP servers (Sales, Support, Internal) and hooking this service into the main user-facing Chat API.

## Proposed Changes

### Backend

#### [MODIFY] [agent_service.py](file:///e:/AntiGravityProj/MultiTenantAgent/backend/app/services/agent_service.py)
- Review and potentially refine [process_message](file:///e:/AntiGravityProj/MultiTenantAgent/backend/app/services/agent_service.py#66-148) for robust error handling.
- Ensure [_get_server_params](file:///e:/AntiGravityProj/MultiTenantAgent/backend/app/services/agent_service.py#38-64) correctly locates server scripts in different environments.

#### [MODIFY] [verify_mcp.py](file:///e:/AntiGravityProj/MultiTenantAgent/verify_mcp.py)
- Fix import paths to correctly resolve `app` module when running from project root.

#### [MODIFY] [chat.py](file:///e:/AntiGravityProj/MultiTenantAgent/backend/app/routers/chat.py)
- Integrate `agent_service.process_message` into the [send_message_rest](file:///e:/AntiGravityProj/MultiTenantAgent/backend/app/routers/chat.py#183-207) endpoint (currently returning a placeholder).

## Security & Safety

> [!IMPORTANT]
> The Agent layer currently runs MCP servers as local subprocesses. While safe for internal servers (`sales`, `support`), future custom servers will require sandboxing (e.g., Docker).

### Security Verification
- **Tenant Isolation**: Verify [chat.py](file:///e:/AntiGravityProj/MultiTenantAgent/backend/app/routers/chat.py) enforces `conversation.tenant_id == tenant.id`.
- **API Security**: Run [verify_security.py](file:///e:/AntiGravityProj/MultiTenantAgent/verify_security.py) to test API Key enforcement and Domain Whitelisting.
- **Input Validation**: Ensure [agent_service.py](file:///e:/AntiGravityProj/MultiTenantAgent/backend/app/services/agent_service.py) sanitizes inputs before passing to MCP tools.

### Verification Plan

### Automated Tests
- Run [verify_mcp.py](file:///e:/AntiGravityProj/MultiTenantAgent/verify_mcp.py) to test AgentService in isolation.
- Run [verify_backend.py](file:///e:/AntiGravityProj/MultiTenantAgent/verify_backend.py) to test the full API flow.
- Run [verify_security.py](file:///e:/AntiGravityProj/MultiTenantAgent/verify_security.py) to validate auth & isolation.

### Manual Verification
- Use `python verify_mcp.py` to observe console output for tool execution.
