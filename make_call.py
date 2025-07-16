import asyncio
import os
import logging
from pathlib import Path
from dotenv import load_dotenv
from livekit import api
import json

# Load environment variables
load_dotenv(dotenv_path=Path(__file__).parent.parent.parent / '.env')

# Set up logging
logger = logging.getLogger("make-call")
logger.setLevel(logging.INFO)

# Configuration
room_name = "my-roomssss"
agent_name = "COD-Telephony-Agent"
outbound_trunk_id = os.getenv("SIP_OUTBOUND_TRUNK_ID")

async def make_call(phone_number):
    """Create a dispatch and add a SIP participant to call the phone number"""
    lkapi = api.LiveKitAPI()
    
    # Create agent dispatch
    logger.info(f"Creating dispatch for agent {agent_name} in room {room_name}")
    metadata_json = json.dumps({"phone_number": phone_number, "order_num": "1008"})
    dispatch = await lkapi.agent_dispatch.create_dispatch(
        api.CreateAgentDispatchRequest(
            agent_name=agent_name, room=room_name, metadata=metadata_json
        )
    )
    logger.info(f"Created dispatch: {dispatch}")
    
    # Close API connection
    await lkapi.aclose()

async def main():
    # Replace with the actual phone number including country code
    phone_number = "+17783589263"
    await make_call(phone_number)

if __name__ == "__main__":
    asyncio.run(main())