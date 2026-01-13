
import asyncio
from app.services.agent_service import agent_service

async def test_agent():
    print("=== Testing Sales Agent ===")
    response_sales = await agent_service.process_message(
        tenant_id="t1",
        app_type="sales",
        user_message="What is the price of Nike shoes?",
        conversation_history=[]
    )
    print(f"User: What is the price of Nike shoes?\nAgent:\n{response_sales}\n")

    print("=== Testing Support Agent ===")
    response_support = await agent_service.process_message(
        tenant_id="t2",
        app_type="support",
        user_message="Please check status of TICKET-123",
        conversation_history=[]
    )
    print(f"User: Please check status of TICKET-123\nAgent:\n{response_support}\n")

    print("=== Testing Internal Agent ===")
    response_internal = await agent_service.process_message(
        tenant_id="t3",
        app_type="internal",
        user_message="System health check",
        conversation_history=[]
    )
    print(f"User: System health check\nAgent:\n{response_internal}\n")

if __name__ == "__main__":
    asyncio.run(test_agent())
