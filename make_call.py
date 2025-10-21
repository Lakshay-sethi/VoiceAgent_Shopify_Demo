import asyncio
import os
import logging
from pathlib import Path
from dotenv import load_dotenv
from livekit import api
import json
from shopify import ShopifyService
from utilities import get_language_code_by_state
import uuid


# Load environment variables
load_dotenv(".env")

# Set up logging
logger = logging.getLogger("call-creator")
logger.setLevel(logging.INFO)

# Initialize the Shopify service
shopify_service = ShopifyService()

# Configuration
room_name = "my-roomssss"
agent_name = "COD-Telephony-Agent"
outbound_trunk_id = os.getenv("SIP_OUTBOUND_TRUNK_ID")
print("Outbound Trunk ID:", outbound_trunk_id)


async def initialize_chat_context(order_num: str) -> dict:
    """Initialize the chat context with customer information from Shopify
    We can retrieve order details from Shopify and set them in the context.
    """
    metadata = {}

    # To be made dynamic later
    # For now, we will use a hardcoded phone number
    # Ideally, this should be fetched from the order details
    phone_number = ""
    ################################

    # Fetch order details from Shopify
    logger.info(f"Fetching order details for order number: {order_num}")
    order = await shopify_service.get_order_by_number(order_num)

    # Determine the language based on the shipping address province
    language = (
        get_language_code_by_state(order.shipping_address.province)
        if order and order.shipping_address
        else "hi-IN"
    )

    # Creating the knowledge base to be used by the agent
    logger.info(
        f"Creating knowledge base for order number: {order_num} and language: {language}"
    )
    if order:
        metadata = {
            "customer_name": f"{order.customer.first_name} {order.customer.last_name}",
            "product_name": order.line_items[0].name,
            "language": language,
            "phone_number": phone_number,  # Currently hardcoded, can be dynamic
            "shipping_details": {
                "address1": order.shipping_address.address1,
                "city": order.shipping_address.city,
                "province": order.shipping_address.province,
                "country": order.shipping_address.country,
                "zip": order.shipping_address.zip,
            },
        }
    else:
        metadata = {"order_num": order_num, "language": language}

    return metadata


async def make_call(order_num: str) -> None:
    metadata = await initialize_chat_context(order_num)

    # Create a unique room name using order number and short UUID
    short_uuid = uuid.uuid4().hex[:8]
    room_name = f"{order_num}-room-{short_uuid}"

    """Create a dispatch and add a SIP participant to call the phone number"""
    lkapi = api.LiveKitAPI()

    # Create agent dispatch
    logger.info(f"Creating dispatch for agent {agent_name} in room {room_name}")
    metadata_json = json.dumps(metadata)

    dispatch = await lkapi.agent_dispatch.create_dispatch(
        api.CreateAgentDispatchRequest(
            agent_name=agent_name, room=room_name, metadata=metadata_json
        )
    )
    logger.info(f"Created dispatch: {dispatch}")

    # Close API connection
    await lkapi.aclose()


async def main():
    # Start the call process by providing the order number
    # Replace with the actual order number you want to use
    order_num = "1007"
    await make_call(order_num)


if __name__ == "__main__":
    asyncio.get_event_loop().run_until_complete(main())
