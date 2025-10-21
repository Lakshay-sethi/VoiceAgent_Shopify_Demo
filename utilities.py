from enum import Enum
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
        Language.ENGLISH.value: "Hello Sir, I hope you're doing well! I'm calling from our Shopify store regarding your recent order. I just wanted to quickly confirm your Cash on Delivery and double-check your delivery address, so we can make sure your order reaches you on time. If you have any questions or need help, please feel free to ask!",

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


