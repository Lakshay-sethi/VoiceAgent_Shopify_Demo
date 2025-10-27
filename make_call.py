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
agent_name = "COD-Telephony-Agent"
outbound_trunk_id = os.getenv("SIP_OUTBOUND_TRUNK_ID")
livekit_api_key = os.getenv("LIVEKIT_API_KEY")
livekit_api_secret = os.getenv("LIVEKIT_API_SECRET")
livekit_url = os.getenv("LIVEKIT_URL")

print("Outbound Trunk ID:", outbound_trunk_id)


# Validate required environment variables
if not all([outbound_trunk_id, livekit_api_key, livekit_api_secret, livekit_url]):
    raise ValueError("Missing required environment variables. Check your .env file.")


async def initialize_chat_context(language: str, phone_number: str = None) -> dict:
    """Initialize the chat context with language and phone number"""
    metadata = {}

    # Use provided phone number or default
    if not phone_number:
        phone_number = "+17783589263"  # Default phone number

    # Validate phone number format (E.164)
    if not phone_number.startswith("+") or len(phone_number) < 10:
        logger.warning(f"Invalid phone number format: {phone_number}")
        phone_number = "+1" + phone_number.lstrip("+").replace("-", "").replace(" ", "")

    logger.info(f"Using phone number: {phone_number}")
    logger.info(f"Using language: {language}")

    # Creating the knowledge base to be used by the agent
    logger.info(f"Creating knowledge base for language: {language}")

    metadata = {
        "language": language,
        "phone_number": phone_number,
        "customer_name": "Caller",  # Generic customer name
        "call_type": "language_test",
        "call_purpose": f"Testing voice agent in {language} language",
    }

    return metadata


async def make_call(language: str, phone_number: str = None) -> dict:
    """Create a dispatch and add a SIP participant to call the phone number"""
    call_info = {"room_name": None, "call_id": None, "status": "initiating"}

    try:
        metadata = await initialize_chat_context(language, phone_number)
        phone_number = metadata.get("phone_number")

        if not phone_number:
            raise ValueError("Phone number not found in metadata")

        # Create a unique room name using language and short UUID
        short_uuid = uuid.uuid4().hex[:8]
        room_name = f"{language.replace('-', '_')}-room-{short_uuid}"
        call_id = f"call-{language.replace('-', '_')}-{short_uuid}"

        call_info["room_name"] = room_name
        call_info["call_id"] = call_id  # Initialize LiveKit API with proper credentials
        lkapi = api.LiveKitAPI(
            url=livekit_url, api_key=livekit_api_key, api_secret=livekit_api_secret
        )

        # Create the room first
        logger.info(f"Creating room: {room_name}")
        try:
            room = await lkapi.room.create_room(api.CreateRoomRequest(name=room_name))
            logger.info(f"Created room: {room.name}")
        except Exception as e:
            logger.warning(f"Room might already exist: {e}")

        # Create agent dispatch
        logger.info(f"Creating dispatch for agent {agent_name} in room {room_name}")
        metadata_json = json.dumps(metadata)

        dispatch = await lkapi.agent_dispatch.create_dispatch(
            api.CreateAgentDispatchRequest(
                agent_name=agent_name, room=room_name, metadata=metadata_json
            )
        )
        logger.info(f"Created dispatch: {dispatch}")

        # Wait a bit for the agent to join
        await asyncio.sleep(2)

        # Create SIP participant to make the call
        logger.info(f"Creating SIP participant for phone number: {phone_number}")

        sip_participant = await lkapi.sip.create_sip_participant(
            api.CreateSIPParticipantRequest(
                sip_trunk_id=outbound_trunk_id,
                sip_call_to=phone_number,
                room_name=room_name,
                participant_identity=f"caller-{language.replace('-', '_')}-{short_uuid}",
                participant_name=f"Call to {phone_number}",
                participant_metadata=metadata_json,
            )
        )

        logger.info(f"SIP participant created successfully: {sip_participant}")
        logger.info(f"Call initiated to {phone_number} in {language} language")

        call_info["status"] = "call_initiated"
        return call_info

    except Exception as e:
        logger.error(f"Failed to make call: {e}")
        call_info["status"] = "failed"
        call_info["error"] = str(e)
        return call_info
    finally:
        # Close API connection
        if "lkapi" in locals():
            await lkapi.aclose()


async def main():
    """Main function to test call creation"""
    # Start the call process by providing the language
    language = "hi-IN"  # Default to Hindi

    try:
        await make_call(language)
        logger.info("Call creation completed successfully")
    except Exception as e:
        logger.error(f"Call creation failed: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
