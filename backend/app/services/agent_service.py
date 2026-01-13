
import asyncio
import os
from contextlib import AsyncExitStack
from typing import Optional, List, Dict, Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from app.core.config import settings

class AgentService:
    """
    Central Service to handle Agent interactions using MCP.
    This acts as the MCP 'Host' or 'Client' that connects to various MCP Servers.
    """
    
    def __init__(self):
        # Configuration for our demo servers
        # In a real app, this would come from the Database (Tenant -> AppType -> ServerConfig)
        self.server_configs = {
            "sales": {
                "command": "python",
                "args": ["-m", "backend.mcp_servers.sales_server"], 
                "env": None
            },
            "support": {
                "command": "python",
                "args": ["-m", "backend.mcp_servers.support_server"],
                "env": None
            },
            "internal": {
                "command": "python",
                "args": ["-m", "backend.mcp_servers.internal_server"],
                "env": None
            }
        }

    async def _get_server_params(self, app_type: str) -> Optional[StdioServerParameters]:
        config = self.server_configs.get(app_type)
        if not config:
            return None
            

        # We need to ensure we are running from the root of the project for the module import to work
        cwd = os.getcwd() 
        current_args = list(config["args"]) # copy
        
        # Heuristic: If we are running inside 'backend' dir, strip the 'backend.' prefix
        if cwd.endswith("backend") or cwd.endswith("backend" + os.sep):
             escaped_args = []
             for arg in current_args:
                 if arg.startswith("backend.mcp_servers"):
                     escaped_args.append(arg.replace("backend.mcp_servers", "mcp_servers"))
                 else:
                     escaped_args.append(arg)
             current_args = escaped_args
        
        return StdioServerParameters(
            command=config["command"],
            args=current_args,
            env=config["env"],
            cwd=cwd # Run from current working dir
        )


    async def process_message(self, tenant_id: str, app_type: str, user_message: str, conversation_history: List[Dict[str, str]], images: List[str] = None) -> str:
        """
        Main entry point.
        1. Connects to the appropriate MCP Server.
        2. Lists Tools.
        3. Simple Heuristic "LLM" (enhanced with history context).
        """
        
        server_params = await self._get_server_params(app_type)
        if not server_params:
            return f"Agent Error: No MCP server configured for app type '{app_type}'."

        async with AsyncExitStack() as stack:

            # Connect to MCP Server
            # Note: We use stdio_client which runs the subprocess
            read, write = await stack.enter_async_context(stdio_client(server_params))
            session = await stack.enter_async_context(ClientSession(read, write))
            
            await session.initialize()
            
            # List Tools
            result = await session.list_tools()
            tools = result.tools
            tool_names = [t.name for t in tools]
            
            response_text = f"Connected to {app_type.upper()} Agent.\nAvailable Tools: {', '.join(tool_names)}.\n"
            
            # Context Summary (Mocking LLM Reading History)
            if conversation_history:
                response_text += f"\n(I see previous {len(conversation_history)} messages in context)"
                
            if images:
                response_text += f"\n(I received {len(images)} image(s). Vision processing is mocked, but I see them!)"
            
            triggered_tool = None
            kw_args = {}
            
            # Heuristic Logic for Demo
            msg_lower = user_message.lower()
            
            if app_type == "sales":
                if "price" in msg_lower or "lookup" in msg_lower:
                    triggered_tool = "lookup_product"
                    # simplistic extraction
                    kw_args = {"name": "Test Product"} 
                    if "shoe" in msg_lower: kw_args["name"] = "Nike Air"
                elif "discount" in msg_lower:
                    triggered_tool = "calculate_discount"
                    kw_args = {"price": 100, "discount_code": "SAVE20"}
                    
            elif app_type == "support":
                if "ticket" in msg_lower or "status" in msg_lower:
                    triggered_tool = "check_ticket_status"
                    kw_args = {"ticket_id": "TICKET-123"}
                elif "search" in msg_lower or "help" in msg_lower:
                    triggered_tool = "search_knowledge_base"
                    kw_args = {"query": user_message}

            elif app_type == "internal":
                if "health" in msg_lower or "status" in msg_lower:
                    triggered_tool = "get_system_health"
                    kw_args = {}
                elif "echo" in msg_lower:
                    triggered_tool = "echo_admin"
                    kw_args = {"message": user_message}
            
            # Execute Tool
            if triggered_tool:
                response_text += f"\n🤖: I noticed you want to use `{triggered_tool}`. Calling it now...\n"
                try:
                    tool_result = await session.call_tool(triggered_tool, arguments=kw_args)
                    # MCP returns a list of content (Text or Image)
                    # We just grab the text for now
                    tool_output = "".join([c.text for c in tool_result.content if c.type == 'text'])
                    response_text += f"\n✅ **Tool Output**:\n{tool_output}"
                except Exception as e:
                    response_text += f"\n❌ Tool Error: {str(e)}"
            else:
                response_text += "\n(No specific tool triggered by keyword. Try asking about 'price', 'ticket', or 'health')"

            return response_text

# Singleton
agent_service = AgentService()
