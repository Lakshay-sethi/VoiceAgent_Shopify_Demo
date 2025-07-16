# -*- coding: utf-8 -*-
from dotenv import load_dotenv
from enum import Enum
from livekit import agents
from livekit.agents import (
    AgentSession, 
    Agent, 
    RoomInputOptions, 
    function_tool,
    BackgroundAudioPlayer,
    BuiltinAudioClip,
    AudioConfig,
    ChatContext
)
from livekit.plugins import (
    openai,
    cartesia,
    deepgram,
    noise_cancellation,
    silero,
    sarvam
)
from livekit import api, rtc
from livekit.agents import get_job_context
from datetime import datetime
import json
import asyncio
from livekit.plugins.turn_detector.multilingual import MultilingualModel
from shopify import ShopifyService
import logging
load_dotenv()

# Set up logging
logger = logging.getLogger("make-call")
logger.setLevel(logging.INFO)

class Language(Enum):
    BENGALI = "bn-IN"
    ENGLISH = "en-IN"
    GUJARATI = "gu-IN"
    HINDI = "hi-IN"
    KANNADA = "kn-IN"
    MALAYALAM = "ml-IN"
    MARATHI = "mr-IN"
    ODIA = "od-IN"
    PUNJABI = "pa-IN"
    TAMIL = "ta-IN"
    TELUGU = "te-IN"


# Initialize the Shopify service
shopify_service = ShopifyService()

async def hangup_call():
    """Helper function to hang up the call"""
    ctx = get_job_context()
    print("cgb", ctx)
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


def get_language_code_by_state(state_name: str) -> str:
    """Return the language code (for TTS/ASR) spoken in an Indian state, given its name."""
    state_language_codes = {
        "Andhra Pradesh": "te-IN",      # Telugu
        "Arunachal Pradesh": "hi-IN",   # Hindi
        "Assam": "bn-IN",               # Bengali 
        "Bihar": "hi-IN",               # Hindi
        "Chhattisgarh": "hi-IN",        # Hindi
        "Goa": "en-IN",                 # English 
        "Gujarat": "gu-IN",             # Gujarati
        "Haryana": "hi-IN",             # Hindi
        "Himachal Pradesh": "hi-IN",    # Hindi
        "Jharkhand": "hi-IN",           # Hindi
        "Karnataka": "kn-IN",           # Kannada
        "Kerala": "ml-IN",              # Malayalam
        "Madhya Pradesh": "hi-IN",      # Hindi
        "Maharashtra": "mr-IN",         # Marathi
        "Manipur": "en-IN",             # English 
        "Meghalaya": "en-IN",           # English 
        "Mizoram": "en-IN",             # English 
        "Nagaland": "en-IN",            # English
        "Odisha": "od-IN",              # Odia
        "Punjab": "pa-IN",              # Punjabi
        "Rajasthan": "hi-IN",           # Hindi
        "Sikkim": "en-IN",              # English 
        "Tamil Nadu": "ta-IN",          # Tamil
        "Telangana": "te-IN",           # Telugu
        "Tripura": "bn-IN",             # Bengali
        "Uttar Pradesh": "hi-IN",       # Hindi
        "Uttarakhand": "hi-IN",         # Hindi
        "West Bengal": "bn-IN",         # Bengali
        "Andaman and Nicobar Islands": "en-IN", # English 
        "Chandigarh": "hi-IN",          # Hindi
        "Dadra and Nagar Haveli and Daman and Diu": "gu-IN", # Gujarati
        "Delhi": "hi-IN",               # Hindi
        "Jammu and Kashmir": "hi-IN",   # Hindi 
        "Ladakh": "hi-IN",              # Hindi
        "Lakshadweep": "ml-IN",         # Malayalam
        "Puducherry": "ta-IN",          # Tamil
    }
    return state_language_codes.get(state_name.title(), "en-IN")
def greet_user(language: str) -> str:
    """Function to greet the user depending on the language preference"""
    print(f"Greeting user in language: {language}")
    
    # Define greetings in different languages
    greetings = {
        Language.ENGLISH.value: "Hello Sir, how are you? I am calling you today because you placed an order on our Shopify store. I just wanted to confirm your Cash on Delivery and also verify the delivery address once, so that you receive your order on time.",

        Language.HINDI.value: "हैलो सर, आप कैसे हैं? मैं आपको आज इसलिए कॉल कर रही हूँ क्योंकि आपने हमारी Shopify स्टोर से ऑर्डर दिया था। बस आपका Cash on Delivery कन्फर्म करना था और डिलीवरी एड्रेस की डिटेल्स भी एक बार वेरिफाई करनी थी, ताकि आपको समय पर डिलीवरी हो सके।",

        Language.TAMIL.value: "ஹலோ சர், எப்படி இருக்கிறீர்கள்? நீங்கள் எங்கள் Shopify கடையில் ஒரு ஆர்டர் செய்துள்ளீர்கள் என்பதற்காக நான் இன்று உங்களை அழைக்கிறேன். உங்கள் Cash on Delivery மற்றும் டெலிவரி முகவரியை ஒருமுறை உறுதி செய்ய வேண்டும், இதனால் உங்கள் ஆர்டர் நேரத்திற்கு மிஞ்சாமல் சேரும்.",

        Language.TELUGU.value: "హలో సర్, మీరు ఎలా ఉన్నారు? మీరు మా Shopify స్టోర్ నుండి ఆర్డర్ పెట్టారని నేను ఈ రోజు మీరు కలవడానికి కాల్ చేస్తున్నాను. మీ Cash on Delivery ను నిర్ధారించుకోవడం మరియు డెలివరీ చిరునామా ఒకసారి ధృవీకరించుకోవడం అవసరం, తద్వారా మీ ఆర్డర్ సమయానికి చేరుతుంది.",

        Language.KANNADA.value: "ಹಲೋ ಸರ್, ನೀವು ಹೇಗಿದ್ದೀರಾ? ನೀವು ನಮ್ಮ Shopify ಅಂಗಡಿಯಿಂದ ಆರ್ಡರ್ ಇಟ್ಟಿದ್ದೀರಾ ಎಂದು ನಾನು ಇಂದು ನಿಮ್ಮನ್ನು ಕರೆಸುತ್ತೇನೆ. ನಿಮ್ಮ Cash on Delivery ಅನ್ನು ದೃಢೀಕರಿಸಬೇಕು ಮತ್ತು ಡೆಲಿವರಿ ವಿಳಾಸವನ್ನು ಒಂದೇ ಸಾರಿ ಪರಿಶೀಲಿಸಬೇಕು, ώστε您的订单准时送达。",

        Language.MALAYALAM.value: "ഹലോ സാർ, നിങ്ങൾ എങ്ങനെയിരിക്കുന്നു? നിങ്ങൾ ഞങ്ങളുടെ Shopify സ്റ്റോറിൽ ഓർഡർ ചെയ്തതിനാൽ ഞാൻ ഇന്ന് നിങ്ങളെ വിളിക്കുന്നു. നിങ്ങളുടെ Cash on Delivery സ്ഥിരീകരിക്കുകയും ഡെലിവറി വിലാസം ഒരിക്കൽ പരിശോദിക്കുകയും ചെയ്യണം, അതിനാൽ നിങ്ങൾക്ക് ഓർഡർ സമയത്ത് ലഭിക്കണം.",
        
        Language.GUJARATI.value: "હેલો સર, તમે કેમ છો? તમે અમારી Shopify સ્ટોર પર ઓર્ડર આપ્યો છે તે માટે હું આજે તમને કોલ કરી રહ્યો છું. તમારું Cash on Delivery કન્ફર્મ કરવું અને ડિલિવરી એડ્રેસને એકવાર ચકાસવું જરૂરી છે, જેથી તમારું ઓર્ડર સમયસર પહોંચે.",

        Language.PUNJABI.value: "ਹੈਲੋ ਸਰ, ਤੁਸੀਂ ਕਿਵੇਂ ਹੋ? ਮੈਂ ਤੁਹਾਨੂੰ ਅੱਜ ਇਸ ਲਈ ਕਾਲ ਕਰ ਰਿਹਾ ਹਾਂ ਕਿਉਂਕਿ ਤੁਸੀਂ ਸਾਡੀ Shopify ਸਟੋਰ ਤੋਂ ਆਰਡਰ ਕੀਤਾ ਸੀ। ਮੈਂ ਤੁਹਾਡੇ Cash on Delivery ਦੀ ਪੁਸ਼ਟੀ ਕਰਨੀ ਹੈ ਅਤੇ ਡਿਲਿਵਰੀ ਪਤੇ ਨੂੰ ਇੱਕ ਵਾਰੀ ਜਾਂਚਣਾ ਹੈ, ਤਾਂ ਜੋ ਤੁਹਾਡਾ ਆਰਡਰ ਸਮੇਂ 'ਤੇ ਮਿਲ ਸਕੇ।",
        
        Language.BENGALI.value: "হ্যালো স্যার, আপনি কেমন আছেন? আমি আজ আপনাকে কল করছি কারণ আপনি আমাদের Shopify স্টোর থেকে একটি অর্ডার দিয়েছেন। আমি আপনার Cash on Delivery নিশ্চিত করতে এবং ডেলিভারি ঠিকানা একবার যাচাই করতে চাই, যাতে আপনার অর্ডার সময়মতো পৌঁছে যায়।",

        Language.MARATHI.value: "नमस्कार सर, तुम्ही कसे आहात? तुम्ही आमच्या Shopify स्टोअरवर ऑर्डर दिल्यामुळे मी आज तुम्हाला कॉल करत आहे. तुमचे Cash on Delivery कन्फर्म करणे आणि डिलिव्हरी पत्ता एकदा तपासणे आवश्यक आहे, जेणेकरून तुमचे ऑर्डर वेळेवर पोहोचेल.",
        
        Language.ODIA.value: "ହେଲୋ ସର୍, ଆପଣ କେମିତି ଅଛନ୍ତି? ଆପଣ ଆମ Shopify ସ୍ଟୋରରୁ ଏକ ଅର୍ଡର କରିଥିବାରୁ ମୁଁ ଆଜି ଆପଣଙ୍କୁ କଲ୍ କରୁଛି। ମୋତେ ଆପଣଙ୍କର Cash on Delivery ପ୍ରମାଣିତ କରିବାକୁ ଓ ଡେଲିଭେରୀ ଠିକଣାକୁ ଗୋଟେ ବାର ପରୀକ୍ଷା କରିବାକୁ ପଡ଼ିବ, ଯାହାଦ୍ୱାରା ଆପଣଙ୍କର ଅର୍ଡର ସମୟରେ ପହଞ୍ଚିବ।",
    }

    # Default greeting in Hindi if language not found
    default_greeting = greetings[Language.HINDI.value]
    
    return greetings.get(language, default_greeting)



# "#1007"
async def initialize_chat_context(order_num: str) -> ChatContext:
    """Initialize the chat context with customer information from Shopify
       We can retrieve order details from Shopify and set them in the context.
    """ 
    order = await shopify_service.get_order_by_number(order_num)
    language = get_language_code_by_state(order.shipping_address.province) if order and order.shipping_address else "hi-IN"
    if order:
            initial_ctx = ChatContext()
            initial_ctx.add_message(
                role="assistant",
                content=f"The user's name is {order.customer.first_name} {order.customer.last_name}, and the product they ordered is {order.line_items[0].name}. Talk to me in {language} language. Shipping details are {order.shipping_address.address1}, {order.shipping_address.city}, {order.shipping_address.province}, {order.shipping_address.country}, {order.shipping_address.zip}.",
            )
    else:
            initial_ctx = ChatContext()
            initial_ctx.add_message(
                role="assistant",
                content="I couldn't retrieve the order details."
            )
    return initial_ctx, language

class Assistant(Agent):

    def __init__(self, chat_ctx: ChatContext) -> None:
        super().__init__(chat_ctx=chat_ctx, instructions="You are a female customer support agent for a Shopify store. You will be calling customers to confirm their orders and delivery details. Speak in the language specified in the chat context. While answering take a natural pause of 0.5 seconds at the end of your message to simulate a natural conversation flow. When you are done with the call, end the call using the end_call tool. If you detect a voicemail system, use the detected_answering_machine tool to leave a message and hang up. When the user starts talking proactively confirm their details.",)

    # @function_tool()
    # async def detected_answering_machine(self):
    #     """Call this tool if you have detected a voicemail system, AFTER hearing the voicemail greeting"""
    #     await self.session.generate_reply(
    #         instructions="Leave a voicemail message letting the user know you'll call back later."
    #     )
    #     await asyncio.sleep(0.5) # Add a natural gap to the end of the voicemail message
    #     await hangup_call()
    
    
    # @function_tool
    # async def end_call(self, ctx: agents.RunContext):
    #     """Called when the user wants to end the call"""
    #     # let the agent finish speaking
    #     current_speech = ctx.session.current_speech
    #     if current_speech:
    #         await current_speech.wait_for_playout()

    #     await hangup_call()
         
async def entrypoint(ctx: agents.JobContext):
    # Connect the agent to the LiveKit room associated with the job.
    await ctx.connect()
    # This function saves the transcript of the conversation to a file when the agent is shutting down.
    # async def write_transcript():
    #     current_date = datetime.now().strftime("%Y%m%d_%H%M%S")

    #     # This example writes to the temporary directory, but you can save to any location
    #     filename = f"/tmp/transcript_{ctx.room.name}_{current_date}.json"
        
    #     with open(filename, 'w') as f:
    #         json.dump(session.history.to_dict(), f, indent=2)
            
    #     print(f"Transcript for {ctx.room.name} saved to {filename}")

    # ctx.add_shutdown_callback(write_transcript)
    
    # This block attempts to start a recording (egress) of the room's audio.
    # The recording is saved to an S3 bucket.
    # try:
    #     lkapi = api.LiveKitAPI()
        
    #     # Set up recording
    #     req = api.RoomCompositeEgressRequest(
    #         room_name=ctx.room.name,
    #         audio_only=True,
    #         file_outputs=[
    #             api.EncodedFileOutput(
    #                 file_type=api.EncodedFileType.OGG,
    #                 filepath=f"{ctx.room.name}.ogg",
    #                 # S3 configuration for uploading the recording.
    #                 s3=api.S3Upload(
    #                     access_key=os.environ.get("AWS_S3_ACCESS_KEY"),
    #                     secret=os.environ.get("AWS_S3_SECRET_KEY"),
    #                     region="eu-north-1",
    #                     bucket="livekit-calls"
    #                 )
    #             )
    #         ],
    #     )
    #     print("Starting room egress...")
    #     egress_info = await lkapi.egress.start_room_composite_egress(req)
    #     await lkapi.aclose()
    #     egress_id = getattr(egress_info, "egress_id", None) or getattr(egress_info, "egressId", None)
    #     print(f"Egress started successfully. Egress ID: {egress_id}")
    # except Exception as e:
    #     print(f"Error starting egress: {e}")

    # Check for a phone number in the job metadata to determine if this is an outbound call.
    phone_number = None
    order_num = '1007'
    if ctx.job.metadata:
        try:
            metadata = json.loads(ctx.job.metadata)
            phone_number = metadata.get("phone_number")
            order_num = metadata.get("order_num")
        except json.JSONDecodeError:
            print("Error: Invalid JSON in job metadata")
    print("wdwdwdwd",ctx.job.metadata)
    #print(ctx.job)
    print("mkk", ctx.room.metadata)
    # If a phone number is provided, initiate an outbound SIP call.
    logger.info(f"Dialing {phone_number} to room {ctx.room.name}")

    if phone_number:
        print(f"Attempting to place outbound call to: {phone_number}")
        try:
            # Use the LiveKit API to create a new SIP participant, effectively making a call.
            await ctx.api.sip.create_sip_participant(api.CreateSIPParticipantRequest(
                room_name=ctx.room.name,
                sip_trunk_id='ST_DjK8ZhRSwHio', # The specific SIP trunk to use.
                sip_call_to= f"sip:+{phone_number}@your-sip-provider.com",
                participant_identity=phone_number, # Identity for the participant in the room.
                wait_until_answered=True, # Wait for the call to be answered before proceeding.
            ))
            print(f"Call to {phone_number} was answere.")
        except api.TwirpError as e:
            # Handle errors during SIP call creation, like the call not being answered.
            print(f"Error creating SIP participant: {e.message}")
            await ctx.shutdown()
            return
    
    initial_ctx, language = await initialize_chat_context(order_num)
    session = AgentSession(
        vad=ctx.proc.userdata["vad"],
        stt=
        #deepgram.STT(model="nova-3", language="multi"),
        sarvam.STT(
                language=language,
                model="saarika:v2.5",
            ),
        llm=openai.LLM(model="gpt-4o-mini"),
        #tts=cartesia.TTS(model="sonic-2", voice="f786b574-daa5-4673-aa0c-cbe3e8534c02"),
        tts=sarvam.TTS(
                target_language_code=language,
                speaker="anushka",
                enable_preprocessing=True,
            ),
        
        #turn_detection=MultilingualModel(),
    )

    

    await session.start(
        room=ctx.room,
        agent=Assistant(chat_ctx=initial_ctx),
        room_input_options=RoomInputOptions(
            # LiveKit Cloud enhanced noise cancellation
            # - If self-hosting, omit this parameter
            # - For telephony applications, use `BVCTelephony` for best results
            noise_cancellation=noise_cancellation.BVCTelephony(), 
        ),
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


def prewarm(proc: agents.JobProcess):
    proc.userdata["vad"] = silero.VAD.load()
    
if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint, prewarm_fnc=prewarm, agent_name="COD-Telephony-Agent"))
