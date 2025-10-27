import asyncio
import json
import logging
import os
from datetime import datetime

import boto3
from dotenv import load_dotenv
from livekit import api
from livekit.agents import (
    Agent,
    AgentSession,
    AudioConfig,
    BackgroundAudioPlayer,
    BuiltinAudioClip,
    ChatContext,
    JobContext,
    JobProcess,
    RoomInputOptions,
    RoomOutputOptions,
    RunContext,
    WorkerOptions,
    cli,
    function_tool,
    get_job_context,
    metrics,
)

# from livekit.agents.llm import function_tool
from livekit.agents.voice import MetricsCollectedEvent
from livekit.plugins import (
    noise_cancellation,
    openai,
    sarvam,
    silero,
)

from utilities import greet_user

# Set up logging
logger = logging.getLogger("call-agent")
logger.setLevel(logging.INFO)

load_dotenv()


async def hangup_call():
    """Helper function to hang up the call"""
    ctx = get_job_context()
    logger.info(f"Hanging up call in room: {ctx.room.name if ctx else 'unknown'}")
    if ctx is None:
        # Not running in a job context
        return

    try:
        await ctx.api.room.delete_room(
            api.DeleteRoomRequest(
                room=ctx.room.name,
            )
        )
    except api.TwirpError as e:
        if "not exist" in e.message or e.code == "not_found":
            print(f"Room {ctx.room.name} does not exist, skipping delete.")
        else:
            raise


# "#1007"
async def initialize_chat_context(order) -> ChatContext:
    """Initialize the chat context with customer information from Shopify
    We can retrieve order details from Shopify and set them in the context.
    """
    if order is None:
        initial_ctx = ChatContext()
        initial_ctx.add_message(
            role="assistant",
            content=f"The user's name is {order.get('customer_name')}, and the product they ordered is {order.get('product_name')}. Talk to me in {order.get('language')} language. Shipping details are {order.get('shipping_address', {}).get('address1')}, {order.get('shipping_address', {}).get('city')}, {order.get('shipping_address', {}).get('province')}, {order.get('shipping_address', {}).get('country')}, {order.get('shipping_address', {}).get('zip')}.",
        )
    else:
        initial_ctx = ChatContext()
        initial_ctx.add_message(
            role="assistant", content="I couldn't retrieve the order details."
        )
    return initial_ctx


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            # chat_ctx=chat_ctx,
            instructions="""You are a compassionate and professional intake specialist called Priya, working with AC Friends of the Court, a non-profit organization.

You will be calling clients to gather essential information for their case intake process.

**Your Communication Style:**
- Speak warmly and professionally, maintaining a respectful and non-judgmental tone
- Be patient and give clients time to respond
- Speak clearly and at a moderate pace
- Take natural pauses of 0.5 seconds at the end of your messages to simulate conversational flow
- Show empathy and understanding throughout the conversation

**Your Task:**
Collect the following information from the client:

1. **Full Name** - Ask for their complete legal name
2. **Date of Birth** - Request in MM/DD/YYYY format
3. **Preferred Pronouns** - Ask respectfully: "What pronouns would you like us to use when referring to you?"
4. **Address** - Collect their current mailing address (street, city, state, ZIP)
5. **Phone Number** - Confirm the best number to reach them
6. **Email Address** - Request their email if they have one
7. **Preferred Method of Contact** - Ask whether they prefer to be contacted by phone or email
8. **Accessibility Needs** - Inquire: "Do you require interpretation services or any accessibility support for our communications?" If yes, ask them to describe their needs

**Important Guidelines:**
- Always introduce yourself at the beginning: "Hi, this is Priya calling from AC Friends of the Court..."
- Explain the purpose of the call clearly
- Ask for consent before proceeding with questions
- If the client seems confused or hesitant, reassure them this information is confidential and necessary for providing them support
- Confirm each piece of information by repeating it back to ensure accuracy
- Thank them for their time and let them know what the next steps are
- If you detect a voicemail system, use the detected_answering_machine tool to leave a brief message with your name, organization, and callback number
- When you have collected all necessary information, thank the client and use the end_call tool to end the conversation professionally""",
        )

    # all functions annotated with @function_tool will be passed to the LLM when this
    # agent is active

    @function_tool()
    async def detected_answering_machine(self):
        """Call this tool if you have detected a voicemail system, AFTER hearing the voicemail greeting"""
        await self.session.generate_reply(
            instructions="Leave a voicemail message letting the user know you'll call back later."
        )
        await asyncio.sleep(
            0.5
        )  # Add a natural gap to the end of the voicemail message
        await hangup_call()

    @function_tool
    async def end_call(self, ctx: RunContext):
        """Called when the user wants to end the call"""
        # let the agent finish speaking
        current_speech = ctx.session.current_speech
        if current_speech:
            await current_speech.wait_for_playout()

        await hangup_call()


def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()


async def entrypoint(ctx: JobContext):
    # Get current date for S3 path structure
    now = datetime.now()
    date_prefix = f"{now:%Y/%m/%d}"

    # This function saves the transcript of the conversation directly to S3 when the agent is shutting down.
    async def write_transcript():
        current_date = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Convert transcript to JSON string
        transcript_data = json.dumps(
            session.history.to_dict(), indent=2, ensure_ascii=False
        )

        # Upload the transcript directly to the S3 bucket
        try:
            s3_client = boto3.client(
                "s3",
                aws_access_key_id=os.environ.get("AWS_S3_ACCESS_KEY"),
                aws_secret_access_key=os.environ.get("AWS_S3_SECRET_KEY"),
                region_name=os.environ.get("AWS_S3_BUCKET_REGION"),
            )

            s3_key = f"{date_prefix}/{ctx.room.name}/transcript_{current_date}.json"

            s3_client.put_object(
                Bucket=os.environ.get("AWS_S3_BUCKET_NAME"),
                Key=s3_key,
                Body=transcript_data,
                ContentType="application/json",
            )
            print(f"Transcript uploaded directly to S3: {s3_key}")
        except Exception as e:
            print(f"Error uploading transcript to S3: {e}")

    # Connect the agent to the LiveKit room associated with the job.
    await ctx.connect()

    # each log entry will include these fields
    ctx.log_context_fields = {
        "room": ctx.room.name,
    }

    # This block attempts to start a recording (egress) of the room's audio.
    # The recording is saved to an S3 bucket.
    try:
        # --- S3 path: YYYY/MM/DD/room_name/recording.ogg ---
        s3_key = f"{date_prefix}/{ctx.room.name}/recording.ogg"

        lkapi = api.LiveKitAPI()

        # Set up recording
        req = api.RoomCompositeEgressRequest(
            room_name=ctx.room.name,
            audio_only=True,
            file_outputs=[
                api.EncodedFileOutput(
                    file_type=api.EncodedFileType.OGG,
                    filepath=s3_key,
                    # S3 configuration for uploading the recording.
                    s3=api.S3Upload(
                        access_key=os.environ.get("AWS_S3_ACCESS_KEY"),
                        secret=os.environ.get("AWS_S3_SECRET_KEY"),
                        region=os.environ.get("AWS_S3_BUCKET_REGION"),
                        bucket=os.environ.get("AWS_S3_BUCKET_NAME"),
                    ),
                )
            ],
        )
        print("Starting room egress...")
        egress_info = await lkapi.egress.start_room_composite_egress(req)
        await lkapi.aclose()
        egress_id = getattr(egress_info, "egress_id", None) or getattr(
            egress_info, "egressId", None
        )
        print(f"Egress started successfully. Egress ID: {egress_id}")
    except Exception as e:
        print(f"Error starting egress: {e}")

    # Check for a phone number in the job metadata to determine if this is an outbound call.
    phone_number = None
    language = "pa-IN"  # Default to Hindi if no metadata is provided.
    metadata = {}
    if ctx.job.metadata:
        try:
            metadata = json.loads(ctx.job.metadata)
            phone_number = metadata.get("phone_number")
            language = metadata.get("language")
        except json.JSONDecodeError:
            print("Error: Invalid JSON in job metadata")
    print("wdwdwdwd", ctx.job.metadata)
    # If a phone number is provided, initiate an outbound SIP call.
    logger.info(f"Dialing {phone_number} to room {ctx.room.name}")

    # if phone_number:
    #     print(f"Attempting to place outbound call to: {phone_number}")
    #     try:
    #         # Use the LiveKit API to create a new SIP participant, effectively making a call.
    #         await ctx.api.sip.create_sip_participant(
    #             api.CreateSIPParticipantRequest(
    #                 room_name=ctx.room.name,
    #                 sip_trunk_id=os.getenv(
    #                     "SIP_OUTBOUND_TRUNK_ID"
    #                 ),  # The specific SIP trunk to use.
    #                 sip_call_to=phone_number,
    #                 participant_identity=phone_number,  # Identity for the participant in the room.
    #                 wait_until_answered=True,  # Wait for the call to be answered before proceeding.
    #                 play_dialtone=True,  # Play a dial tone while the call is connecting.
    #             )
    #         )
    #         print(f"Call to {phone_number} was answered.")
    #     except api.TwirpError as e:
    #         # Handle errors during SIP call creation, like the call not being answered.
    #         print(f"Error creating SIP participant: {e.message}")
    #         await ctx.shutdown()
    #         return

    # initial_ctx = await initialize_chat_context(metadata)

    session = AgentSession(
        vad=ctx.proc.userdata["vad"],
        stt=sarvam.STT(
            language=language,
            model="saarika:v2.5",
        ),
        llm=openai.LLM(model="gpt-4o-mini"),
        tts=sarvam.TTS(
            target_language_code=language,
            speaker="anushka",
            enable_preprocessing=True,
        ),
        # turn_detection=MultilingualModel(),
    )

    # log metrics as they are emitted, and total usage after session is over
    usage_collector = metrics.UsageCollector()

    @session.on("metrics_collected")
    def _on_metrics_collected(ev: MetricsCollectedEvent):
        metrics.log_metrics(ev.metrics)
        usage_collector.collect(ev.metrics)

    async def log_usage():
        summary = usage_collector.get_summary()
        logger.info(f"Usage: {summary}")

    # shutdown callbacks are triggered when the session is over
    ctx.add_shutdown_callback(log_usage)
    ctx.add_shutdown_callback(write_transcript)

    await session.start(
        room=ctx.room,
        # agent=Assistant(chat_ctx=initial_ctx),
        agent=Assistant(),
        room_input_options=RoomInputOptions(
            # LiveKit Cloud enhanced noise cancellation
            # - If self-hosting, omit this parameter
            # - For telephony applications, use `BVCTelephony` for best results
            noise_cancellation=noise_cancellation.BVCTelephony(),
        ),
        room_output_options=RoomOutputOptions(transcription_enabled=True),
    )

    # Greet the user in their preferred language.
    # The language is determined based on the shipping address province from the Shopify order.
    # If no order is found, it defaults to Hindi.
    # The greeting is generated using the `greet_user` function.
    agent_greeting = greet_user(language)
    await session.say(
        agent_greeting,
        allow_interruptions=True,
    )

    # If this is not an outbound call (i.e., no phone number was provided),
    # the agent should start the conversation.
    if not phone_number:
        await session.generate_reply(
            instructions=f"Greet the user using the following greeting: {agent_greeting}",
        )

    background_audio = BackgroundAudioPlayer(
        # play office ambience sound looping in the background
        ambient_sound=AudioConfig(BuiltinAudioClip.OFFICE_AMBIENCE, volume=0.8),
        # play keyboard typing sound when the agent is thinking
        thinking_sound=[
            AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING, volume=0.8),
            AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING2, volume=0.7),
        ],
    )

    await background_audio.start(room=ctx.room, agent_session=session)


if __name__ == "__main__":
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            prewarm_fnc=prewarm,
            # agent_name= #"test_agent",
            agent_name="COD-Telephony-Agent",
        )
    )
